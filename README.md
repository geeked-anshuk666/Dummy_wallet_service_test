# Wallet Service

A production-ready, closed-loop virtual currency wallet built with **Django**, **PostgreSQL**, and **Django REST Framework**. It supports real-time top-ups, bonuses, and spending - all backed by a **double-entry ledger**, **idempotent mutations**, and **row-level concurrency control**.

> **Live API Docs:** [`https://wallet-service-0tjx.onrender.com/docs`](https://wallet-service-0tjx.onrender.com/docs)  
> **Detailed Reference:** See [`README_DETAILED.md`](README_DETAILED.md) for full cURL examples, error code tables, and step-by-step Render deployment guides.

---

## Technical Highlights

- ⚖️ **Double-Entry Ledger**: Every mutation generates a balanced debit + credit pair. Tested zero-sum invariant (`SUM(debits) == SUM(credits)`).
- 🔒 **Deadlock-Free Row Locking**: `SELECT FOR UPDATE` queries enforce ascending UUID lock ordering across wallets to make circular waits impossible.
- 🔁 **Idempotent Mutations**: Replayed requests with matching `Idempotency-Key` headers return original responses safely with zero double-crediting.
- 🩺 **Active Health Probe**: `/api/v1/health` executes a live DB ping (`SELECT 1`), returning HTTP `503` if PostgreSQL disconnects.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Framework** | Django 5.0 + Django REST Framework 3.15 |
| **Database** | PostgreSQL 16 (Full ACID, `SELECT FOR UPDATE`) |
| **Rate Limiting** | `django-ratelimit` (Per-IP in-memory cache) |
| **API Specs** | `drf-spectacular` (OpenAPI 3.0 / Swagger UI) |
| **Containerization** | Docker + Docker Compose |

---

## Quick Start (Docker)

```bash
# Clone repository
git clone https://github.com/geeked-anshuk666/Dummy_wallet_service_test.git
cd Dummy_wallet_service_test

# Start database, run migrations & seed data in one command
docker compose up --build
```

The app is live at **`http://localhost:8080/docs`** with pre-seeded wallets for Alice and Bob.

---

## Architecture Overview

```
Client Request
      │
      ▼
┌─────────────────────┐
│    Rate Limiter      │  ← 60/min mutations, 200/min reads
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│    API View Layer    │  ← Validates Idempotency-Key & payloads
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│    Service Layer     │  ← atomic() + SELECT FOR UPDATE (sorted UUID locks)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Double-Entry       │  ← 1 DEBIT + 1 CREDIT per transfer
│   Ledger Engine      │  ← Enforces zero-sum accounting invariant
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Audit Log Writer    │  ← Append-only, writes OUTSIDE transaction
└─────────────────────┘
```

---

## Core API Endpoints

All mutation endpoints require `Idempotency-Key` and `Content-Type: application/json`.

| Method | Endpoint | Description | Rate Limit |
|--------|----------|-------------|------------|
| `GET` | `/api/v1/wallets` | Discovery endpoint listing non-system wallets | 200/min |
| `POST` | `/api/v1/wallets/{wallet_id}/topup` | Credit user wallet from Treasury | 60/min |
| `POST` | `/api/v1/wallets/{wallet_id}/bonus` | Credit user wallet from Bonus Pool | 60/min |
| `POST` | `/api/v1/wallets/{wallet_id}/spend` | Debit user wallet to Revenue | 60/min |
| `GET` | `/api/v1/wallets/{wallet_id}/balance` | Get current balance | 200/min |
| `GET` | `/api/v1/wallets/{wallet_id}/transactions` | Paginated transaction history | 200/min |
| `GET` | `/api/v1/health` | Active liveness/readiness DB ping | Unlimited |

---

## Testing & Verification

```bash
# Run pytest unit & ledger invariant suite
pytest -v --ignore=wallets/tests/test_concurrency.py

# Run standalone integration test suite
python "Test Suite/run_all.py"

# Run automated linter audit
python .agent/skills/lint-and-validate/scripts/lint_runner.py .
```

---

## Detailed Documentation

For exhaustive information on schema definitions, Render deployment walkthroughs, and error response tables, please consult [`README_DETAILED.md`](README_DETAILED.md).
