# API outline

Base path: `/api/v1`

| Method | Endpoint | Purpose | Auth |
|---|---|---|---|
| POST | `/auth/register` | Register partner | No |
| POST | `/auth/token` | Obtain JWT | No |
| POST | `/referrals` | Create referral | Partner |
| GET | `/referrals` | List own referrals | Partner |
| POST | `/referrals/{code}/click` | Record referral click | Public demo endpoint |
| POST | `/bookings` | Submit booking with Idempotency-Key | Partner |
| GET | `/commissions` | Read own commission ledger | Partner |

The API documentation is generated from FastAPI at `/docs`.
