# Token bucket rate limiter

**Date:** 2026-12-22
**Topic:** Algorithms
**What it is:** A rate limiter that lets clients save up for short bursts while holding them to a fixed long-run rate.
**License:** Original text and simulation; the page includes drawing code from [Anatomy](https://github.com/wheresryan22/anatomy) by Ryan (MIT).

---

Every request must spend a token. Tokens arrive at a fixed rate and pile up to a fixed height, so a quiet client can save up for a burst but can't beat the refill rate for long.

The [interactive page](token-bucket.html) shows this as a machine. A clock dial pushes out one token per turn, a stack holds the saved tokens, a blade pushes one onto each request, and a vane turns away any request without one.

## What to remember

- **Capacity sets the burst.** A full bucket of 6 lets 6 requests through back to back. Pick the largest spike your backend can absorb.
- **Refill sets the long-run rate.** At 0.5 tokens per second, an empty bucket passes one request every 2 seconds, however many arrive.
- **Together they cap any window.** At most capacity + rate × time requests pass. With 6 and 0.5, that is 11 in any 10 seconds.
- **It refuses, it doesn't queue.** A request without a token is turned away at once. If it should wait instead, you want a queue in front.

## Follow the count

Worked by hand for capacity 6 and 0.5 tokens per second, with each group of requests arriving at the same instant.

| Time | Tokens | Arrive | Pass | Refused | Left |
|---|---|---|---|---|---|
| 0 s | 6, full | 10 | 6 | 4 | 0 |
| 4 s | 0 + 2 | 3 | 2 | 1 | 0 |
| 20 s | 0 + 8, capped at 6 | 1 | 1 | 0 | 5 |

Sixteen quiet seconds earned 8 tokens, but the bucket holds 6, so 2 were lost.

## Real limiters skip the clockwork

No timer is needed. Store two values per client, the token count and when it was last updated, and work out the refill when a request arrives.

```
elapsed = now - last
tokens = min(capacity, tokens + elapsed * rate)
last = now

if tokens >= 1:
    tokens -= 1
    allow()
else:
    refuse(429)
```

This version keeps fractions of a token, while the machine drops whole ones. Two things break it in production:

- If several servers share a bucket, reading and writing the count must be one atomic step, or two requests can spend the same token.
- The clock must never run backwards, so use a monotonic one.

## When to choose something else

| Method | A sudden spike | Good fit |
|---|---|---|
| **Token bucket** | Passes up to the saved amount, then refuses | APIs where short bursts are normal. Used by [Stripe](https://stripe.com/blog/rate-limiters) and [Amazon API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html). |
| **Leaky bucket as a queue** | Held and released at a steady rate | Protecting a backend that needs even load. [nginx limit_req](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) delays excess requests by default. |
| **Fixed window** | Can pass almost two windows' worth across a reset | Simple quotas, such as calls per day. |
| **Sliding window** | Smooths over the reset | "N per minute" rules without a separate burst setting. [Cloudflare's design](https://blog.cloudflare.com/counting-things-a-lot-of-different-things/) estimates it from two counters. |

## Try it yourself

Create a limiter with `rate.NewLimiter(0.5, 6)` from [Go's rate package](https://pkg.go.dev/golang.org/x/time/rate). Call `Allow()` ten times in a tight loop, sleep 4 seconds, then call it three more times.

Expect 6 passes and 4 refusals, then 2 passes and 1 refusal, matching the first two rows above. This hasn't been run for this page, and a slow loop could earn a token partway through.

## Sources

Retrieved 2026-12-22.

- [Token bucket, Wikipedia](https://en.wikipedia.org/wiki/Token_bucket): a token every 1/r seconds, at most b held, extras discarded.
- [golang.org/x/time/rate](https://pkg.go.dev/golang.org/x/time/rate): a bucket of size b, initially full, refilled at r tokens per second.
- [API Gateway throttling](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html): treats its limits as targets, not guaranteed ceilings.
- [Scaling your API with rate limiters, Stripe](https://stripe.com/blog/rate-limiters)
- [Counting things, a lot of different things, Cloudflare](https://blog.cloudflare.com/counting-things-a-lot-of-different-things/)
- [ngx_http_limit_req_module, nginx](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html)
- [RFC 6585, section 4](https://www.rfc-editor.org/rfc/rfc6585#section-4): 429 Too Many Requests, with an optional Retry-After header.
