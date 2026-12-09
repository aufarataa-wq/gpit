"""Bounded local HTTP inference server for GPIT."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import threading
import time

import torch

from gpit.model import GPITConfig, GPITModel
from gpit.runtime_memory import IdleSessionCache, KVSessionCache
from gpit.tokenizer import GPITTokenizer


class GPITRuntime:
    def __init__(self, checkpoint, max_concurrent=1, max_input_tokens=512,
                 max_new_tokens=256, queue_timeout=0.1, kv_ttl_seconds=1.0,
                 kv_cache_max_entries=16, kv_cache_max_tokens=8192):
        if max_concurrent < 1:
            raise ValueError("max_concurrent must be at least 1")
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        state = torch.load(checkpoint, map_location="cpu", weights_only=False)
        self.config = GPITConfig(**state["config"])
        self.model = GPITModel(self.config)
        self.model.load_state_dict(state["model"])
        self.model.to(self.device).eval()
        self.tokenizer = GPITTokenizer(state["tokenizer_path"])
        self.max_input_tokens = min(max_input_tokens, self.config.block_size)
        self.max_new_tokens = max_new_tokens
        self.queue_timeout = queue_timeout
        self.max_concurrent = max_concurrent
        self.slots = threading.BoundedSemaphore(max_concurrent)
        self.active = {}
        self.active_lock = threading.RLock()
        self.idle_sessions = IdleSessionCache(ttl_seconds=1.0, max_entries=256)
        self.kv_sessions = KVSessionCache(
            ttl_seconds=kv_ttl_seconds, max_entries=kv_cache_max_entries,
            max_tokens=kv_cache_max_tokens,
        )
        self._sweeper_stop = threading.Event()
        self._sweeper = threading.Thread(target=self._expire_kv_loop, daemon=True)
        self._sweeper.start()
        self.started_at = time.monotonic()

    def _expire_kv_loop(self):
        while not self._sweeper_stop.wait(0.1):
            self.kv_sessions.purge_expired()

    def close(self):
        self._sweeper_stop.set()
        self._sweeper.join(timeout=1.0)
        self.kv_sessions.purge_expired()

    def cancel(self, request_id):
        with self.active_lock:
            event = self.active.get(request_id)
            if event is None:
                return False
            event.set()
            return True

    def metrics(self):
        with self.active_lock:
            active_count = len(self.active)
        result = {
            "device": str(self.device),
            "active_requests": active_count,
            "max_concurrent": self.max_concurrent,
            "idle_session_cache": self.idle_sessions.stats(),
            "gpu_kv_session_cache": self.kv_sessions.stats(),
            "uptime_seconds": round(time.monotonic() - self.started_at, 3),
        }
        if self.device.type == "cuda":
            result["cuda"] = {
                "allocated_bytes": torch.cuda.memory_allocated(self.device),
                "reserved_bytes": torch.cuda.memory_reserved(self.device),
                "peak_allocated_bytes": torch.cuda.max_memory_allocated(self.device),
                "peak_reserved_bytes": torch.cuda.max_memory_reserved(self.device),
                "device_total_bytes": torch.cuda.get_device_properties(self.device).total_memory,
            }
        else:
            result["cuda"] = None
        return result

    def generate(self, payload):
        prompt = payload.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must be a non-empty string")
        if len(prompt) > 12000:
            raise ValueError("prompt exceeds 12000 characters")
        max_new = int(payload.get("max_new_tokens", 128))
        if not 1 <= max_new <= self.max_new_tokens:
            raise ValueError(f"max_new_tokens must be between 1 and {self.max_new_tokens}")
        request_id = str(payload.get("request_id") or "")
        if not request_id or len(request_id) > 128:
            raise ValueError("request_id is required and must be at most 128 characters")
        session_id = str(payload.get("session_id") or "")
        if not self.slots.acquire(timeout=self.queue_timeout):
            return {"error": "server_busy", "message": "Inference capacity is busy; retry shortly.", "status": 429}
        cancel_event = threading.Event()
        with self.active_lock:
            self.active[request_id] = cancel_event
        cached = None
        try:
            system = payload.get("system", "Kamu adalah GPIT, asisten AI berbahasa Indonesia. Jawab dengan jelas dan jujur.")
            history = payload.get("history", [])
            if not isinstance(history, list) or len(history) > 24:
                raise ValueError("history must be a list containing at most 24 messages")
            messages = [{"role": "system", "content": system}]
            for item in history:
                if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"):
                    raise ValueError("history roles must be user or assistant")
                if not isinstance(item.get("content"), str):
                    raise ValueError("history message content must be text")
                messages.append(item)
            messages.append({"role": "user", "content": prompt})
            ids = [self.tokenizer.bos_id]
            for message in messages:
                ids.append(self.tokenizer.id_for("<|" + message["role"] + "|>"))
                ids.extend(self.tokenizer.encode(message["content"]))
                ids.append(self.tokenizer.id_for("<|end|>"))
            ids.append(self.tokenizer.id_for("<|assistant|>"))
            ids = ids[-self.max_input_tokens:]
            if session_id:
                cached = self.kv_sessions.take(session_id, ids)
            input_ids = torch.tensor([ids], dtype=torch.long, device=self.device)
            with torch.inference_mode():
                if cached is None:
                    generated, final_cache = self.model.generate(
                        input_ids, max_new_tokens=max_new,
                        temperature=float(payload.get("temperature", 0.75)),
                        top_k=int(payload.get("top_k", 40)),
                        top_p=float(payload.get("top_p", 0.9)),
                        eos_token_id=self.tokenizer.id_for("<|end|>"),
                        cancel_event=cancel_event, return_cache=True,
                    )
                else:
                    prefix, past_key_values = cached
                    generated, final_cache = self.model.generate(
                        input_ids, max_new_tokens=max_new,
                        temperature=float(payload.get("temperature", 0.75)),
                        top_k=int(payload.get("top_k", 40)),
                        top_p=float(payload.get("top_p", 0.9)),
                        eos_token_id=self.tokenizer.id_for("<|end|>"),
                        cancel_event=cancel_event, past_key_values=past_key_values,
                        cached_prefix_length=len(prefix), return_cache=True,
                    )
            answer_ids = generated[0, len(ids):].tolist()
            end_id = self.tokenizer.id_for("<|end|>")
            if end_id in answer_ids:
                answer_ids = answer_ids[:answer_ids.index(end_id)]
            answer = self.tokenizer.decode(answer_ids).strip()
            if session_id and not cancel_event.is_set() and final_cache is not None:
                cache_length = final_cache[0][0].size(-2)
                # Only retain a cache when it represents the complete beginning
                # of the conversation token sequence. Cropped windows are not reusable
                # as a full-prefix match on the next turn.
                if cache_length == generated.size(1) - 1:
                    prefix_tokens = generated[0, :cache_length].tolist()
                    self.kv_sessions.put(session_id, prefix_tokens, final_cache)
                else:
                    self.kv_sessions.delete(session_id)
            if session_id:
                self.idle_sessions.put(session_id, {"last_request_id": request_id})
            return {
                "request_id": request_id, "answer": answer,
                "cancelled": cancel_event.is_set(),
                "input_tokens": len(ids), "output_tokens": len(answer_ids),
                "kv_cache_reused": cached is not None, "device": str(self.device),
            }
        finally:
            with self.active_lock:
                self.active.pop(request_id, None)
            # Any cache not reinserted above is now request-local and can be released.
            cached = None
            self.slots.release()


def make_handler(runtime):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/health":
                self._send(200, {"status": "ok", "model": "gpit"})
            elif self.path == "/metrics":
                self._send(200, runtime.metrics())
            else:
                self._send(404, {"error": "not_found"})

        def do_POST(self):
            if self.path == "/cancel":
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    payload = json.loads(self.rfile.read(length) or b"{}")
                    cancelled = runtime.cancel(str(payload.get("request_id", "")))
                    self._send(200 if cancelled else 404, {"cancelled": cancelled})
                except (ValueError, json.JSONDecodeError):
                    self._send(400, {"error": "invalid_json"})
                return
            if self.path != "/generate":
                self._send(404, {"error": "not_found"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 65536:
                    self._send(413, {"error": "request_body_too_large"})
                    return
                payload = json.loads(self.rfile.read(length))
                result = runtime.generate(payload)
                status = int(result.pop("status", 200))
                self._send(status, result)
            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                self._send(400, {"error": "invalid_request", "message": str(exc)})
            except Exception:
                self._send(500, {"error": "inference_failed"})

        def log_message(self, fmt, *args):
            return
    return Handler


def main():
    parser = argparse.ArgumentParser(description="Run the local GPIT inference API")
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--host", default=os.getenv("GPIT_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("GPIT_PORT", "8787")))
    parser.add_argument("--max-concurrent", type=int, default=1)
    parser.add_argument("--max-input-tokens", type=int, default=512)
    parser.add_argument("--max-new-tokens", type=int, default=256)
    parser.add_argument("--kv-ttl-seconds", type=float, default=1.0)
    parser.add_argument("--kv-cache-max-entries", type=int, default=16)
    parser.add_argument("--kv-cache-max-tokens", type=int, default=8192)
    args = parser.parse_args()
    runtime = GPITRuntime(
        args.checkpoint, args.max_concurrent, args.max_input_tokens,
        args.max_new_tokens, kv_ttl_seconds=args.kv_ttl_seconds,
        kv_cache_max_entries=args.kv_cache_max_entries,
        kv_cache_max_tokens=args.kv_cache_max_tokens,
    )
    server = ThreadingHTTPServer((args.host, args.port), make_handler(runtime))
    print(f"GPIT inference API listening on http://{args.host}:{args.port}")
    print("Use authenticated reverse-proxy access before binding to a public interface.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        runtime.close()


if __name__ == "__main__":
    main()
