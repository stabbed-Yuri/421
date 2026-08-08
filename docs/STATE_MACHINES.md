# CinemaSeat State Machines (planned)

> **Scaffolding stage.** States documented here are *planned*. No state
> transitions are implemented yet. This file is the contract future
> implementations must respect.

## Booking states

```text
HELD
PAYMENT_PENDING
CONFIRMED
PAYMENT_FAILED
EXPIRED
REFUND_REQUIRED
REFUNDED
```

### Transition overview (planned)

```
HELD             -> PAYMENT_PENDING  (booking initiates payment)
HELD             -> EXPIRED          (hold TTL elapses)
PAYMENT_PENDING  -> CONFIRMED        (gateway success event received)
PAYMENT_PENDING  -> PAYMENT_FAILED   (gateway failure event received)
PAYMENT_PENDING  -> EXPIRED          (pending TTL elapses without callback)
PAYMENT_FAILED   -> REFUND_REQUIRED  (a payment attempt succeeded but later
                                       failed at confirmation; refund flow)
REFUND_REQUIRED  -> REFUNDED         (refund confirmed by gateway)
```

### Booking invariants

- Redis is authoritative for **temporary hold ownership** during `HELD`.
- PostgreSQL is authoritative for **durable bookings** and **confirmed seats**.
- A database uniqueness constraint on `(showtime_id, seat_id)` will protect
  confirmed reservations from double-booking.
- **Terminal states** (`CONFIRMED`, `REFUNDED`, `EXPIRED`) must never be
  overwritten by late responses.

## Payment states

```text
CREATED
SUBMITTING
PENDING
UNKNOWN
SUCCEEDED
FAILED
REFUND_PENDING
REFUNDED
```

### Transition overview (planned)

```
CREATED         -> SUBMITTING   (Payment service calls gateway)
SUBMITTING      -> PENDING      (gateway accepted, awaiting callback)
SUBMITTING      -> FAILED       (gateway rejected synchronously)
PENDING         -> SUCCEEDED    (success callback received)
PENDING         -> FAILED       (failure callback received)
PENDING         -> UNKNOWN      (timeout / no callback within TTL)
UNKNOWN        -> SUCCEEDED    (late success callback)
UNKNOWN        -> FAILED       (late failure callback)
SUCCEEDED       -> REFUND_PENDING (refund requested)
REFUND_PENDING  -> REFUNDED     (refund callback received)
```

### Payment invariants

- Payment callbacks are deduplicated by `event_id` (unique constraint).
- Payment amounts are calculated from trusted server-side catalog data,
  not from client input.
- `SUCCEEDED`, `FAILED`, `REFUNDED` are terminal.

## Concurrency rules (planned)

- A seat hold uses a Redis key such as `hold:{showtime_id}:{seat_id}` with
  a TTL equal to `HOLD_TTL_SECONDS`. The Redis `SET ... NX EX` operation is
  the atomic primitive that prevents double-holds under heavy concurrency.
- A confirmed `(showtime_id, seat_id)` pair is guarded by a PostgreSQL
  `UNIQUE` constraint on the booking table so that even if Redis is bypassed
  or flushed, durable reservations cannot collide.