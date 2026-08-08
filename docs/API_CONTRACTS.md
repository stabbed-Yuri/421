# CinemaSeat API Contracts (planned)

> **Scaffolding stage.** Endpoints listed here are *planned*. None of the
> business endpoints are implemented yet. Only `/health/live` and
> `/health/ready` exist on each service.

All endpoints are served through Nginx on `PUBLIC_BASE_URL` (default
`http://localhost:8080`) unless explicitly marked internal. Internal endpoints
are reachable only on the private Docker network and are **not** exposed via
Nginx.

## Conventions

- `application/json` content type.
- Request IDs: clients may send `X-Request-ID`; services return it in responses.
- Errors are returned as:

  ```json
  {
    "code": "string",
    "message": "string",
    "details": { "...": "..." },
    "request_id": "..."
  }
  ```

## Public operations (planned)

| Method | Path                                              | Service  | Description                              |
|--------|---------------------------------------------------|----------|------------------------------------------|
| GET    | `/api/v1/movies`                                  | Browse   | List movies                              |
| GET    | `/api/v1/movies/{id}`                             | Browse   | Movie details                            |
| GET    | `/api/v1/theatres`                                | Browse   | List theatres                            |
| GET    | `/api/v1/showtimes`                               | Browse   | List showtimes                           |
| GET    | `/api/v1/showtimes/{showtime_id}/seats`           | Booking  | Merged seat map with availability        |
| POST   | `/api/v1/holds`                                   | Booking  | Atomically hold one or more seats        |
| DELETE | `/api/v1/holds/{hold_id}`                         | Booking  | Release a hold                           |
| GET    | `/api/v1/bookings/{booking_id}`                   | Booking  | Booking status                           |
| POST   | `/api/v1/otp/send`                                | Payment  | Send OTP                                 |
| POST   | `/api/v1/otp/verify`                              | Payment  | Verify OTP                               |
| POST   | `/api/v1/payments`                                | Payment  | Start an async payment attempt           |
| POST   | `/api/v1/payments/gateway/callback`               | Payment  | Receive gateway callback (idempotent)    |
| GET    | `/health`                                         | Booking  | Liveness via Nginx (proxied)             |

## Internal operations (planned)

These are reachable only between services on the private network; Nginx will
not route `/internal/*`.

| Method | Path                                                | Service | Description                                  |
|--------|-----------------------------------------------------|---------|----------------------------------------------|
| GET    | `/internal/showtimes/{showtime_id}/layout`          | Browse  | Trusted seat layout and prices              |
| POST   | `/internal/otp/verify`                              | Payment | Internal OTP verification (server-to-server) |
| POST   | `/internal/payments`                               | Payment | Create a payment attempt (Booking -> Payment)|
| POST   | `/internal/refunds`                                | Payment | Request a refund                             |
| POST   | `/internal/payments/events`                        | Payment | Deliver an idempotent payment event to Booking |

## Future response rules

| Condition                                       | HTTP status |
|-------------------------------------------------|-------------|
| Successful seat hold                            | `201 Created`|
| Already-held or sold seat                       | `409 Conflict` |
| Payment initiation                              | `202 Accepted` |
| Invalid or expired hold                         | `409 Conflict` |
| Duplicate gateway callback                      | always `200 OK` |
| Unknown resource                                | `404 Not Found` |
| Dependency unavailable (DB/Redis)               | `503 Service Unavailable` |
| Expected validation failures                    | `422 Unprocessable Entity` |
| **Expected failures must never become generic HTTP 500 responses.** |

## Idempotency

- Payment events delivered to Booking MUST be deduplicated by `event_id`.
- Gateway callbacks MUST be idempotent at the Payment service; duplicate
  callbacks return `200 OK` without state mutation.

## Authorization (future)

- Public endpoints: no auth in scaffolding.
- Internal endpoints: `Authorization: Bearer ${INTERNAL_SERVICE_TOKEN}` (will
  be enforced by services, not Nginx).