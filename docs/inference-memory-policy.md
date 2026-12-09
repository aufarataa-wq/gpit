# GPIT inference memory policy

## One-second idle TTL

GPIT uses a one-second inactivity TTL for two separate caches:

1. A small Python-side session metadata cache (maximum 256 entries).
2. A completed-session GPU KV cache (default maximum 16 sessions and 8,192
   cached prefix tokens).

The KV cache is stored only after a generation has completed. Before a cached
entry is used for a new turn, the server removes it from the idle cache and
checks that the new token sequence begins with the exact cached prefix. A
mismatch discards the entry and GPIT safely computes the prompt again. The
cache is not reused for truncated context windows because their prefix cannot
be proven to match the full conversation sequence.

A background sweeper checks expiry every 100 milliseconds. At expiry, references
to the KV tensors are dropped, making their memory eligible for reuse by
PyTorch's CUDA caching allocator. A request that has taken a cache entry owns it
for the duration of generation; the TTL sweeper cannot evict in-flight state.
Cancellation and errors also leave request-local cache references to be released
when the request exits.

The TTL is configurable with `--kv-ttl-seconds`, default 1.0. Capacity is
bounded with `--kv-cache-max-entries` and `--kv-cache-max-tokens`. A session
cache is an optimization only: the durable conversation history must remain in
the application database and be sent again on the next turn.

## What this does and does not free

When an idle KV entry expires, its live tensor references are released. This
makes the associated VRAM available for reuse by the process allocator. CUDA
may continue to report some of that memory as **reserved** rather than
**allocated**; reserved blocks can still be reused by PyTorch. GPIT deliberately
does not call `torch.cuda.empty_cache()` after every request because repeated
allocator flushes can reduce throughput and increase allocation latency.

The model weights remain resident on the GPU while the model is loaded. The TTL
does not unload model weights, cancel active generation, or promise that the
driver's reported reserved-memory number immediately falls. Metrics report
allocated and reserved memory separately.

## Safety limits and fallback

- Active requests are kept outside the idle KV cache.
- KV reuse requires an exact token-prefix match; otherwise the cache is discarded.
- Cropped/overlong context windows are not retained as reusable session caches.
- KV entries are bounded by both session count and total cached prefix tokens.
- The inference semaphore bounds active generation; default concurrency is one.
- Input, output, and HTTP body limits remain enforced.
- Cancellation is cooperative and checked between generated tokens.

If a cache expires or cannot be reused, GPIT recomputes the prompt from the
conversation history. This can increase latency but does not change the answer's
input context. A one-second TTL is an initial policy, not a proven optimum; it
must be benchmarked on the actual checkpoint and target GPU.

## Verification

Run:

```bash
python -m compileall -q gpit tests
python -m unittest discover -s tests -v
```

Unit tests cover KV-cache equivalence, exact-prefix reuse rules, one-second
expiry, capacity eviction, context limits, generation limits, and cancellation.
A real GPU benchmark is still required before estimating VRAM per user or
production concurrency.
