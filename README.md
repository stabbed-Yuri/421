# CinemaSeat

> **Scaffolding stage.** This repository currently contains the platform
> scaffold (Docker, Nginx, typed configuration, request-ID middleware,
> health endpoints, structured logging, Alembic skeletons, tests). It does
> **not** yet implement movie browsing, seat holding, booking, OTP, payment,
> refunds, or gateway-callback business logic.

A production-oriented CinemaSeat microservices monorepo for browsing
movies, atomically holding seats, and processing payments through an
external gateway. Designed to run locally from a clean clone with one
command and deploy via Nginx under one public base URL.

## Architecture (planned)

```mermaid
flowchart LR
    Client([Client])
    Nginx[Nginx :8080]
    Browse[Browse Service :8000]
    Booking[Booking Service :8000]
    Payment[Payment Service :8000]
    PG_browse[(browse_db)]
    PG_booking[(booking_db)]
    PG_payment[(payment_db)]
    Redis[(Redis 7)]
    GW([Provided gateway :9000])

    Client -- HTTPS --> Nginx
    Nginx -- /api/v1/movies, theatres, showtimes --> Browse
    Nginx -- /api/v1/holds, bookings, seats --> Booking
    Nginx -- /api/v1/otp, payments/gateway/callback --> Payment
    Nginx -- /health --> Booking

    Browse -- catalogue --> PG_browse
    Booking -- holds, bookings, inbox --> PG_booking
    Payment -- OTP, attempts, callbacks, outbox --> PG_payment
    Booking -- holds --> Redis
    Payment -- gateway calls --> GW
    Payment -- idempotent event --> Booking
```

## Service and dependency table

| Service        | Public base path                                                                | Database    | Owned dependency       | Talks to                |
|----------------|----------------------------------------------------------------------------------|-------------|------------------------|-------------------------|
| Nginx          | `http://localhost:8080`                                                          | -           | -                      | Browse/Booking/Payment  |
| Browse         | `/api/v1/movies`, `/api/v1/theatres`, `/api/v1/showtimes`                       | `browse_db` | PostgreSQL             | none                    |
| Booking        | `/api/v1/holds`, `/api/v1/bookings`, `/api/v1/showtimes/{id}/seats`              | `booking_db`| PostgreSQL, Redis      | Browse (private HTTP)   |
| Payment        | `/api/v1/otp`, `/api/v1/payments/gateway/callback`                              | `payment_db`| PostgreSQL             | Provided gateway        |
| Postgres       | -                                                                                | -           | -                      | -                       |
| Redis          | -                                                                                | -           | -                      | -                       |
| Gateway        | host port `9000` (not via Nginx)                                                 | -           | -                      | -                       |

## Deployed URL

> TBD - to be filled in once the Poridhi VM is provisioned.

## Planned requests (not implemented yet)

The future implementation will add:

- `POST /api/v1/holds`
- `GET  /api/v1/showtimes/{showtime_id}/seats`

## Local startup

Prerequisites: Docker Desktop, uv (Python package manager).

```bash
# From a clean clone, no .env copy required - Compose provides safe defaults.
docker compose up --build -d
curl http://localhost:8080/health
docker compose down
```

## Validation commands

```bash
uv sync
uv run ruff check .
uv run mypy services packages
uv run pytest
docker compose config
docker compose up --build -d
docker compose ps
curl http://localhost:8080/health
docker compose down
```

Or use the Makefile targets: `make sync`, `make lint`, `make type`,
`make test`, `make compose-config`, `make up`, `make ps`, `make nginx-health`,
`make down`.

## Inspecting / stopping the stack

```bash
docker compose ps
docker compose logs --tail=50 <service>
docker compose down            # stop
docker compose down -v         # stop + remove volumes
```

## Layout

```
cinemaseat/
├── services/                  # browse, booking, payment
├── packages/common/           # cross-cutting infrastructure only
├── infra/nginx/, infra/postgres/init/
├── tests/integration/
├── loadtests/
├── scripts/
├── docs/
├── compose.yaml
├── pyproject.toml             # uv workspace
├── uv.lock
├── .env.example
├── Makefile
├── README.md
└── DECISIONS.md
```

See `docs/API_CONTRACTS.md` and `docs/STATE_MACHINES.md` for the planned
contracts and state machines.