# PartnerSphere
Production-oriented B2B travel partnership and affiliate platform portfolio project.

Demonstrates FastAPI, PostgreSQL, Redis, Kafka, transactional outbox, idempotent booking ingestion, commission ledger, Prometheus metrics, Docker Compose, pytest and GitHub Actions.

> Demo portfolio project only. It does not connect to Expedia or process real bookings/payments.

## Start
```bash
cp .env.example .env
docker compose up --build
```
API docs: http://localhost:8000/docs | Health: http://localhost:8000/health | Prometheus: http://localhost:9090 | Grafana: http://localhost:3000 (admin/admin)

## Demo flow
1. `POST /api/v1/auth/register` with `{"name":"Demo Partner","email":"partner@example.com","password":"ChangeMe123!"}`
2. Login at `POST /api/v1/auth/token` using form fields `username` and `password`.
3. Create referral with `POST /api/v1/referrals` and bearer token.
4. Record a click with `POST /api/v1/referrals/{code}/click`.
5. Submit booking to `POST /api/v1/bookings` with `Idempotency-Key` header.
6. Check `GET /api/v1/commissions` after the Kafka worker processes the event.

## Architecture
API writes booking and outbox event in one database transaction. An outbox publisher forwards events to Kafka. A commission worker consumes booking events and writes ledger entries. Unique database constraints make commission creation idempotent under at-least-once delivery.

## Production hardening checklist
- Rotate secrets; use a secret manager and TLS.
- Add refresh-token rotation, email verification and admin approval.
- Add Kafka DLQ, schema registry and consumer lag alerts.
- Add OpenTelemetry collector and distributed tracing.
- Add integration tests against ephemeral PostgreSQL/Redis/Kafka.
- Add k6 load tests and publish reproducible benchmark results.
- Use managed data services, backups, network policies and hardened Grafana credentials.


## Run without Docker (API only)
Create a virtual environment, install `requirements.txt`, set `DATABASE_URL=sqlite:///./partnersphere.db`,
then run `uvicorn app.main:app --reload`. Kafka and the commission worker require the infrastructure
services in Docker Compose. Redis is optional for local API use because the limiter fails open.

## Tests
```bash
pip install -r requirements.txt
pytest -q
```

## Load test
With the stack running and k6 installed:
```bash
k6 run load-tests/k6-smoke.js
```

## Security note
This is an educational reference implementation, not a production-ready financial platform.
Before real-world use, conduct security review, threat modeling, concurrency testing, privacy review,
and operational readiness testing.
