# GPIT inference memory policy

## One-second idle TTL

The default reusable-session metadata cache policy is **1 second of inactivity**.
The cache is bounded (default maximum: 256 entries), uses a monotonic clock,
expires entries on access or insertion, and evicts least-recently-used entries
when the bound is reached. The TTL is configurable by constructing
`IdleSessionCache(ttl_seconds=...)`; production configuration should keep it at
1.0 unless benchmark evidence justifies a reviewed change.

The one-second TTL applies only to **idle reusable session state**. It does not
cancel or evict an in-flight generation. The serving layer must keep active
requests outside this idle cache and must release request-local tensors when
generation completes or is cancelled. Session history needed for future turns
should be persisted separately (for example in the application database) and
re-tokenized/reconstructed after the short cache expires.

## Important GPU distinction

This policy is a bounded Python-side cache primitive. It does not yet provide
paged attention, GPU KV-cache allocation, continuous batching, per-request GPU
memory accounting, or a CUDA allocator purge. The current GPIT model generation
path recomputes the prompt on each generation step and has no KV-cache interface.
Therefore this commit is a safe foundation and testable session-expiry policy,
not a claim that GPU VRAM is already automatically reclaimed in a production
multi-user server.

PyTorch/CUDA may retain freed blocks in its caching allocator for reuse. That
reserved memory is not necessarily occupied by live tensors and should not be
forcibly emptied after every request. Doing so can reduce throughput and cause
expensive allocations. The runtime should monitor allocated and reserved VRAM
separately, cap concurrency, enforce context/output limits, and benchmark actual
workloads before setting user concurrency limits.

## Intended request lifecycle

1. Validate request and enforce input/context/output limits.
2. Admit it through a bounded queue/semaphore.
3. Keep all in-flight request state alive until generation ends or is cancelled.
4. Release request-local tensors and references in a `finally` block.
5. Store only small, reusable, completed session metadata in the idle cache.
6. Expire that idle entry after 1 second without access.
7. Keep durable conversation history outside GPU memory; reconstruct context on
   the next request if needed.

## Verification

Run:

```bash
python -m compileall -q gpit tests
python -m unittest discover -s tests -v
```

The tests use a deterministic clock to verify the exact one-second expiry,
refresh behavior, thread-safe bounded-cache implementation, and LRU eviction.
A real GPU serving benchmark remains required before describing GPIT as
production-ready or estimating supported concurrent users.
