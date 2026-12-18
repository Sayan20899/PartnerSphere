# Architecture decisions

## Application shape
The initial implementation is a modular monolith: business capabilities are separated into routers, schemas, models and service/worker boundaries, while deployment remains simple. This avoids premature microservice overhead while preserving extraction paths.

## Booking event reliability
Booking state and its `booking.confirmed` outbox event are committed in one PostgreSQL transaction. The publisher forwards the event to Kafka and marks the outbox row published. A crash after Kafka acknowledgement but before the database update can cause duplicate delivery; consumers therefore must be idempotent.

## Commission correctness
The commission worker checks for an existing `(booking_id, entry_type)` ledger entry and a unique database constraint enforces the invariant. Commission amounts use Decimal arithmetic and a configurable rate. The ledger is append-oriented; refunds should be implemented as reversal entries, not destructive edits.

## Redis
Redis backs a basic per-IP/per-route fixed-window rate limiter. It fails open when Redis is unavailable to avoid taking down the API; production policy should be enforced at a gateway and keyed by authenticated partner/API credential.

## Known demo limitations
- Click tracking is a simple counter, not fraud-resistant.
- JWT access tokens are short-lived but refresh-token rotation is not implemented.
- Kafka topic creation uses broker defaults; production should provision topics explicitly.
- The sample Compose Kafka cluster is single-broker and is not highly available.
- The API uses create_all for local convenience; production should use reviewed Alembic migrations.
