# GPIT inference server and GPU memory lifecycle

## Implemented runtime stage

`python -m gpit.serve --checkpoint checkpoints/conversational.pt` starts a
local HTTP inference server on 127.0.0.1:8787. It provides:

- `GET /health` for a liveness response.
- `GET /metrics` for active requests, concurrency limit, idle metadata and GPU
  KV cache statistics, uptime, and CUDA allocated/reserved/peak/total memory.
- `POST /generate` for a bounded generation request.
- `POST /cancel` with a client-generated request_id to signal cooperative
  cancellation.

The server defaults to one concurrent generation. Busy requests receive HTTP
429 rather than silently building an unbounded queue. Increase concurrency only
after benchmarking the actual checkpoint, context/output lengths, and target GPU.

## GPU KV cache and one-second TTL

The model supports per-layer attention KV caching. Prompt prefill computes the
initial context once; generated tokens reuse cached keys and values. A completed
session may retain its KV tensors for one second after the response so the next
turn can reuse them, but only when the next token sequence begins with the exact
cached token prefix. If the prefix differs, the cache expires, or the context
was cropped, GPIT safely recomputes the prompt.

The idle KV cache is bounded by default to 16 sessions and 8,192 prefix tokens.
A background sweeper checks the one-second TTL every 100 ms. It drops references
to expired GPU tensors; PyTorch can then reuse the freed blocks. A request takes
its cache entry out of the idle store before generation, so active KV tensors
cannot expire mid-request. Model weights stay loaded in VRAM. CUDA allocator
reserved memory may remain visible after tensors are released, but those blocks
are reusable by the process. The server does not flush the allocator after each
request.

Tune with `--kv-ttl-seconds`, `--kv-cache-max-entries`, and
`--kv-cache-max-tokens`. Durable chat history remains in the application
database, not in this short-lived GPU cache.

## Memory safety behavior

- Input is capped at the model context window and at 12,000 characters.
- Output is capped by the server's configured max-new-token limit.
- Request body is capped at 64 KiB.
- Concurrent requests are bounded by a semaphore; overload returns 429.
- Cancellation is cooperative and checked between generated tokens.
- CUDA metrics distinguish live allocated memory from allocator-reserved memory.
- Cache reuse requires exact prefix matching; mismatch falls back to full prefill.

## API examples

Generate (the client creates a unique request_id for each in-flight request):

```json
POST /generate
{
  "request_id": "client-generated-unique-id",
  "session_id": "opaque-session-id",
  "prompt": "Jelaskan apa itu gravitasi.",
  "max_new_tokens": 100
}
```

Cancel:

```json
POST /cancel
{"request_id": "client-generated-unique-id"}
```

Metrics: `GET /metrics`.

The server is bound to loopback by default and has no built-in authentication.
Do not expose it directly to the public internet. Use an authenticated API
gateway/reverse proxy, TLS, rate limits, and per-user quotas before public
deployment.

## Verification boundary

Unit tests cover KV-cache equivalence, prefix validation, TTL expiry and
capacity eviction, context bounds, generation limits, and cooperative
cancellation. CI uses CPU tests. This does not establish measured VRAM per user,
GPU-specific throughput, production concurrency, or safe public deployment.
Those require a trained checkpoint and benchmarks on the target GPU.
