# GPIT inference server and GPU memory lifecycle

## Implemented runtime stage

`python -m gpit.serve --checkpoint checkpoints/conversational.pt` starts a local
HTTP inference server on 127.0.0.1:8787. It provides:

- `GET /health` for a liveness response.
- `GET /metrics` for active requests, concurrency limit, idle metadata-cache
  count, uptime, and CUDA allocated/reserved/peak/total memory when CUDA exists.
- `POST /generate` for one bounded generation request.
- `POST /cancel` with a request_id to signal cooperative cancellation.

The server defaults to one concurrent generation to avoid guessing GPU capacity.
Set a higher `--max-concurrent` only after benchmarking the actual checkpoint,
context lengths, output lengths, and target GPU. Busy requests receive HTTP 429
rather than silently building an unbounded queue.

The model now supports per-layer attention KV caching. Prefill computes the
prompt once; subsequent generated tokens reuse cached keys and values. When the
configured context window is full, generation rebuilds the cache from the
truncated active context. The cache is request-local and released when the
generation function exits. The one-second idle TTL remains for small session
metadata only; it does not expire an in-flight request or preserve conversation
history. Clients send history with each request, so durable chat history belongs
in the application database, not GPU memory.

## Memory safety behavior

- Input is capped at the model context window and at 12,000 characters.
- Output is capped by the server's configured max-new-token limit.
- Request body is capped at 64 KiB.
- Concurrent requests are bounded by a semaphore; overload returns 429.
- Cancellation is cooperative and checked between generated tokens.
- CUDA metrics distinguish live allocated memory from allocator-reserved memory.
- The server does not call `torch.cuda.empty_cache()` after each request. The
  caching allocator can reuse freed blocks; forcing cache flushes repeatedly can
  harm latency and throughput.

## API examples

Generate:

```json
POST /generate
{
  "prompt": "Jelaskan apa itu gravitasi.",
  "max_new_tokens": 100,
  "session_id": "opaque-session-id"
}
```

Cancel a request:

```json
POST /cancel
{"request_id": "request-id-returned-by-client"}
```

Metrics:

```text
GET /metrics
```

The server is intentionally bound to loopback by default and has no built-in
authentication. Do not expose it directly to the public internet. Use an
authenticated API gateway/reverse proxy, TLS, rate limits, and per-user quotas
before public deployment.

## Verification boundary

Unit tests verify KV-cache equivalence against full-prefix attention, context
bounds, generation length, and cooperative cancellation. CI runs CPU tests.
This does not establish measured VRAM per user, production-grade throughput,
GPU-specific concurrency, or safe public deployment. Those require a trained
checkpoint and benchmarks on the target GPU.
