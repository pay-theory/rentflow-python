# RentFlow — Product Specification

## Overview

RentFlow is a property management rent tracking application built with Python and Flask. A small landlord (Maria Santos) manages 6 rental units across 2 buildings. She currently tracks all rent payments against a single bank account using this app.

**Purpose as a demo:** This app is the "before" state. It has no virtual account management. An AI coding tool will be used to integrate KeyVAM, adding virtual sub-accounts per rental unit for payment routing and reconciliation.

---

## Personas

| Name | Role | Description |
|------|------|-------------|
| Maria Santos | Landlord/Owner | Owns 6 units across 2 buildings. Uses the app daily to track rent. |
| Carlos Reyes | Property Manager | On-site manager who marks payments received. |

---

## Data Model

### Building
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PK, auto-increment | Primary key |
| name | String(100) | NOT NULL | Building name |
| address | String(200) | NOT NULL | Full street address |

### Unit
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PK, auto-increment | Primary key |
| building_id | Integer | FK → Building.id, NOT NULL | Parent building |
| unit_number | String(10) | NOT NULL | e.g., "2A" |
| monthly_rent | Numeric(10,2) | NOT NULL | Rent amount in USD |

Relationships: `Building.units` → backref list of Unit. `Unit.building` → parent Building.

### Tenant
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PK, auto-increment | Primary key |
| unit_id | Integer | FK → Unit.id, NOT NULL, UNIQUE | One tenant per unit |
| first_name | String(50) | NOT NULL | First name |
| last_name | String(50) | NOT NULL | Last name |
| email | String(100) | NOT NULL | Contact email |
| lease_start | Date | NOT NULL | Lease start date |
| lease_end | Date | NOT NULL | Lease end date |

Relationships: `Unit.tenant` → uselist=False, single Tenant. `Tenant.unit` → parent Unit.

### Payment
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PK, auto-increment | Primary key |
| tenant_id | Integer | FK → Tenant.id, NOT NULL | Paying tenant |
| amount | Numeric(10,2) | NOT NULL | Payment amount in USD |
| payment_date | Date | NOT NULL | Date payment received |
| method | String(20) | NOT NULL, one of: "check", "cash", "transfer" | Payment method |
| status | String(20) | NOT NULL, one of: "received", "pending", "late" | Payment status |
| notes | String(500) | nullable, default NULL | Optional notes |

Relationships: `Tenant.payments` → backref list of Payment, ordered by payment_date desc. `Payment.tenant` → parent Tenant.

---

## Seed Data

All seed data is deterministic. No random values.

### Buildings

| id | name | address |
|----|------|---------|
| 1 | Elm Street Apartments | 742 Elm Street, Springfield, IL 62701 |
| 2 | Oak Park Residences | 318 Oak Park Drive, Springfield, IL 62702 |

### Units

| id | building_id | unit_number | monthly_rent |
|----|-------------|-------------|-------------|
| 1 | 1 | 1A | 1200.00 |
| 2 | 1 | 1B | 1100.00 |
| 3 | 1 | 2A | 1350.00 |
| 4 | 2 | 101 | 950.00 |
| 5 | 2 | 102 | 950.00 |
| 6 | 2 | 103 | 1050.00 |

### Tenants

| id | unit_id | first_name | last_name | email | lease_start | lease_end |
|----|---------|------------|-----------|-------|-------------|-----------|
| 1 | 1 | James | Cooper | james.cooper@email.com | 2025-06-01 | 2026-05-31 |
| 2 | 2 | Priya | Sharma | priya.sharma@email.com | 2025-08-01 | 2026-07-31 |
| 3 | 3 | David | Kim | david.kim@email.com | 2025-03-01 | 2026-02-28 |
| 4 | 4 | Angela | Torres | angela.torres@email.com | 2025-09-01 | 2026-08-31 |
| 5 | 5 | Marcus | Johnson | marcus.johnson@email.com | 2025-11-01 | 2026-10-31 |
| 6 | 6 | Sarah | Chen | sarah.chen@email.com | 2025-07-01 | 2026-06-30 |

### Payments (18 total — 3 per tenant)

Each tenant has payments for January 2026, February 2026, and March 2026. Amounts match the unit's monthly_rent. All payments are on the 1st of the month except where noted.

| id | tenant_id | amount | payment_date | method | status | notes |
|----|-----------|--------|-------------|--------|--------|-------|
| 1 | 1 | 1200.00 | 2026-01-01 | check | received | NULL |
| 2 | 1 | 1200.00 | 2026-02-01 | check | received | NULL |
| 3 | 1 | 1200.00 | 2026-03-01 | check | received | NULL |
| 4 | 2 | 1100.00 | 2026-01-01 | transfer | received | NULL |
| 5 | 2 | 1100.00 | 2026-02-01 | transfer | received | NULL |
| 6 | 2 | 1100.00 | 2026-03-01 | transfer | received | NULL |
| 7 | 3 | 1350.00 | 2026-01-01 | transfer | received | NULL |
| 8 | 3 | 1350.00 | 2026-02-15 | transfer | late | Paid 2 weeks late |
| 9 | 3 | 1350.00 | 2026-03-01 | transfer | received | NULL |
| 10 | 4 | 950.00 | 2026-01-01 | cash | received | NULL |
| 11 | 4 | 950.00 | 2026-02-01 | cash | received | NULL |
| 12 | 4 | 950.00 | 2026-03-01 | cash | pending | Not yet confirmed |
| 13 | 5 | 950.00 | 2026-01-01 | check | received | NULL |
| 14 | 5 | 950.00 | 2026-02-01 | check | received | NULL |
| 15 | 5 | 950.00 | 2026-03-01 | check | received | NULL |
| 16 | 6 | 1050.00 | 2026-01-01 | transfer | received | NULL |
| 17 | 6 | 1050.00 | 2026-02-01 | transfer | received | NULL |
| 18 | 6 | 1050.00 | 2026-03-01 | transfer | received | NULL |

**Computed totals for March 2026 (the "current month" for seed data purposes):**
- Total expected rent: $6,600.00 (sum of all 6 units' monthly_rent)
- Total received (March, status="received"): $5,650.00 (all except Angela Torres's pending $950)
- Total pending: $950.00 (Angela Torres)
- Total late: $0.00 (David Kim's late was in Feb)

**Elm Street Apartments (building 1) March totals:**
- Expected: $3,650.00 (1200 + 1100 + 1350)
- Received: $3,650.00 (all three paid)

**Oak Park Residences (building 2) March totals:**
- Expected: $2,950.00 (950 + 950 + 1050)
- Received: $2,000.00 (Marcus + Sarah, but not Angela's pending)

---

## Routes & Pages

### GET /
**Dashboard.** Returns HTTP 200.

Template: `dashboard.html`

Content:
- Three Bootstrap `card` components at the top in a row:
  - "Expected This Month" — displays $6,600.00 (sum of all unit monthly_rent)
  - "Received This Month" — displays sum of payments where status="received" AND payment_date is in the current calendar month (year and month match)
  - "Outstanding" — displays Expected minus Received
- Below cards: a Bootstrap `table` listing all buildings:
  - Columns: Building Name, Address, Units
  - Building name is an `<a>` link to `/buildings/{id}`
  - "Units" column shows count of units in that building

### GET /buildings/<int:id>
**Building detail.** Returns HTTP 200 on found, HTTP 404 on not found.

Use `get_or_404()` pattern. On 404, render `404.html` template with message "Building not found".

Template: `building_detail.html`

Content:
- `<h1>` with building name
- `<p>` with building address
- Bootstrap `table` of units in this building:
  - Columns: Unit, Tenant, Monthly Rent, Status
  - Unit number is an `<a>` link to `/units/{id}`
  - Tenant shows "first_name last_name"
  - Monthly Rent formatted as "$X,XXX.XX"
  - Status column shows a Bootstrap badge for the tenant's most recent payment in the current month:
    - Payment with status "received" → `<span class="badge bg-success">Received</span>`
    - Payment with status "pending" → `<span class="badge bg-warning text-dark">Pending</span>`
    - Payment with status "late" → `<span class="badge bg-danger">Late</span>`
    - No payment record this month → `<span class="badge bg-secondary">No Payment</span>`

### GET /units/<int:id>
**Unit detail.** Returns HTTP 200 on found, HTTP 404 on not found.

Template: `unit_detail.html`

Content:
- `<h1>` with "Unit {unit_number} — {building.name}"
- `<p>` with "Monthly Rent: $X,XXX.XX"
- Bootstrap `card` with tenant info:
  - Name: "first_name last_name"
  - Email: tenant email (as mailto link)
  - Lease: "lease_start to lease_end" (formatted YYYY-MM-DD)
- Bootstrap `table` of all payments for this unit's tenant:
  - Columns: Date, Amount, Method, Status, Notes
  - Sorted by payment_date descending (newest first)
  - Status uses same badge colors as building detail
  - Amount formatted as "$X,XXX.XX"
  - Notes shows value or empty cell if NULL

### GET /payments
**Payment ledger.** Returns HTTP 200.

Template: `payments.html`

Content:
- Filter controls at top:
  - `<select>` dropdown with options: "All Statuses", "Received", "Pending", "Late"
  - Dropdown value maps to query parameter `?status=received`, `?status=pending`, `?status=late`
  - Selecting "All Statuses" navigates to `/payments` (no query param)
  - Use JavaScript `onchange` to navigate: `window.location.href = '/payments?status=' + this.value`
- Bootstrap `table` of payments:
  - Columns: Date, Tenant, Unit, Building, Amount, Method, Status
  - Tenant shows "first_name last_name"
  - Sorted by payment_date descending
  - **No pagination.** Display all payments. (18 records is small enough.)
- "Record Payment" Bootstrap `btn btn-primary` button links to `/payments/new`

### GET /payments/new
**New payment form.** Returns HTTP 200.

Template: `payment_form.html`

Content:
- `<h1>Record New Payment</h1>`
- `<form method="POST" action="/payments">`
- Form fields:
  - Tenant: `<select name="tenant_id">` with all tenants as options, display "first_name last_name (Unit unit_number)"
  - Amount: `<input type="number" name="amount" step="0.01" min="0.01" required>`
  - Date: `<input type="date" name="payment_date" required>`
  - Method: `<select name="method">` with options: "check", "cash", "transfer"
  - Status: `<select name="status">` with options: "received", "pending", "late"
  - Notes: `<textarea name="notes" rows="3"></textarea>`
  - Submit: `<button type="submit" class="btn btn-primary">Record Payment</button>`
- If validation errors exist (passed from POST route via flash or template variable `errors`), display them in a Bootstrap `alert alert-danger` div above the form listing each error as a `<li>`.

### POST /payments
**Create payment.** Server-side validation. On success: redirect HTTP 302 to `/payments`. On failure: re-render `payment_form.html` with HTTP 200 and error messages.

Validation rules:
1. `tenant_id` must be present and reference an existing tenant → error: "Please select a tenant."
2. `amount` must be present and > 0 → error: "Amount must be greater than zero."
3. `payment_date` must be present and a valid date → error: "Please provide a valid date."
4. `method` must be one of "check", "cash", "transfer" → error: "Invalid payment method."
5. `status` must be one of "received", "pending", "late" → error: "Invalid payment status."

On success: create Payment record, redirect to `/payments`.

### GET /reports
**Reports page.** Returns HTTP 200.

Template: `reports.html`

Content:
- **Section 1: "Rent Collection by Building"**
  - Bootstrap `table`:
    - Columns: Building, Expected, Received, Outstanding, Collection Rate
    - One row per building
    - Expected = sum of monthly_rent for units in building
    - Received = sum of payments with status="received" AND payment_date in current month for tenants in building
    - Outstanding = Expected - Received
    - Collection Rate = (Received / Expected) × 100, displayed as "XX.X%"

- **Section 2: "Monthly Collection Trend"**
  - Bootstrap `table`:
    - Columns: Month, Expected, Received, Collection Rate
    - One row per month for the last 3 months (Jan 2026, Feb 2026, Mar 2026 with seed data)
    - Expected = sum of all units' monthly_rent (same each month: $6,600.00)
    - Received = sum of payments with status="received" where payment_date falls in that month
    - Collection Rate = (Received / Expected) × 100

### Error Handling

Create `templates/404.html`:
- Extends base.html
- Shows "Page Not Found" heading and a link back to dashboard

In `app.py`, register a 404 error handler:
```python
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404
```

---

## Technical Stack

| Component | Choice | Version |
|-----------|--------|---------|
| Language | Python | 3.11+ |
| Framework | Flask | 3.1.0 |
| ORM | Flask-SQLAlchemy | 3.1.1 |
| Database | SQLite | file-based |
| Templates | Jinja2 | (bundled with Flask) |
| CSS | Bootstrap | 5.3.3 via CDN |
| Testing | pytest | 8.3.4 |
| Coverage | pytest-cov | 6.0.0 |

**Bootstrap CDN links for base.html:**
```html
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
```

**Do NOT use Flask-Migrate.** Use `db.create_all()` directly in `seed.py` and in test fixtures. This app has no migration history and no need for Alembic.

---

## Project Structure

```
rentflow/
├── app.py                  # Flask app factory, config, error handlers
├── models.py               # SQLAlchemy models (Building, Unit, Tenant, Payment)
├── routes/
│   ├── __init__.py          # Empty file
│   ├── dashboard.py         # Blueprint "dashboard", GET /
│   ├── buildings.py         # Blueprint "buildings", GET /buildings/<id>
│   ├── units.py             # Blueprint "units", GET /units/<id>
│   ├── payments.py          # Blueprint "payments", GET /payments, GET /payments/new, POST /payments
│   └── reports.py           # Blueprint "reports", GET /reports
├── templates/
│   ├── base.html            # Bootstrap 5 layout with navbar
│   ├── dashboard.html       # Dashboard with stat cards and building table
│   ├── building_detail.html # Building detail with unit table
│   ├── unit_detail.html     # Unit detail with tenant card and payment history
│   ├── payments.html        # Payment ledger with filter and table
│   ├── payment_form.html    # New payment form with validation errors
│   ├── reports.html         # Reports with two tables
│   └── 404.html             # Not found page
├── seed.py                  # Deterministic database seeder
├── requirements.txt         # Pinned dependencies
├── tests/
│   ├── conftest.py          # Fixtures: app, client, seeded_db
│   ├── test_models.py       # M-01 through M-09
│   ├── test_dashboard.py    # D-01 through D-04
│   ├── test_buildings.py    # B-01 through B-04
│   ├── test_units.py        # U-01 through U-04
│   ├── test_payments.py     # P-01 through P-09
│   └── test_reports.py      # R-01 through R-04
├── SPEC.md
├── TEST_PLAN.md
├── BUILD_PLAN.md
└── README.md
```

---

## App Factory Pattern

```python
# app.py skeleton
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def create_app(config=None):
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rentflow.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'dev-secret-key'

    if config:
        app.config.update(config)

    db.init_app(app)

    # Register blueprints
    from routes.dashboard import bp as dashboard_bp
    from routes.buildings import bp as buildings_bp
    from routes.units import bp as units_bp
    from routes.payments import bp as payments_bp
    from routes.reports import bp as reports_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(buildings_bp)
    app.register_blueprint(units_bp)
    app.register_blueprint(payments_bp)
    app.register_blueprint(reports_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template('404.html'), 404

    return app

# Only run if executed directly
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
```

Each blueprint uses `bp = Blueprint('name', __name__)`.

---

## VAM Integration Surface (for future reference)

These are the points where KeyVAM would be integrated. The current app does NOT implement these — they exist only to document the integration opportunity.

1. **Virtual account per Unit** — When a unit is created, a VAM sub-account should be provisioned. The `Unit` model would gain a `vam_account_id` field.
2. **Payment routing** — When a payment is recorded, it would be associated with the unit's virtual sub-account instead of the single parent account.
3. **Balance per unit** — The unit detail page would show the virtual account balance from VAM.
4. **Reconciliation report** — The reports page would pull per-account transaction data from VAM for reconciliation.
5. **Account lifecycle** — When a lease ends and a unit is vacated, the virtual sub-account could be closed.

---

## KeyBank Product Integration Requirements

These are the features to be built by integrating KeyBank's API products. Each phase adds a Key product. The integration tool will build the actual API calls — these requirements define **what** each feature does, what data model changes are needed, what new routes/UI are required, and what the user-facing behavior should be.

### Phase 1: KeyVAM — Virtual Sub-Accounts per Unit

**Key Product:** KeyVAM (Virtual Account Management)

**Purpose:** Each rental unit gets its own virtual sub-account under the property management company's single physical KeyBank account. This replaces the current "all payments land in one undifferentiated bank account" model with per-unit financial isolation.

**Data Model Changes:**
- `Unit` table: add `vam_account_id` (string, nullable) — the KeyVAM sub-account identifier
- `Unit` table: add `vam_account_status` (string, nullable) — "active", "closed", "pending"
- New table `VamEvent` — log of all VAM operations: `id`, `unit_id`, `event_type` (account_created, account_closed, balance_checked), `payload` (JSON), `created_at`

**New Features:**
- When a unit is created, provision a VAM sub-account and store the `vam_account_id`
- Unit detail page shows the VAM account ID and status
- When a unit is vacated (or deleted), close the VAM sub-account
- Admin page or dashboard section: "VAM Accounts" showing all units with their VAM account IDs and statuses

**New Routes:**
- `POST /units/<id>/vam/provision` — create VAM sub-account for a unit, store `vam_account_id`
- `POST /units/<id>/vam/close` — close VAM sub-account
- `GET /units/<id>/vam/status` — return VAM account details (balance, status)

---

### Phase 2: Account Validation — Verify Tenant Bank Accounts

**Key Product:** Account Validation API v2

**Purpose:** Before collecting rent via ACH, verify that the tenant's bank account is valid and that the tenant is an authorized account holder. This reduces ACH returns and fraud.

**Data Model Changes:**
- `Unit` table (or new `Tenant` table): add `tenant_bank_routing` (string, nullable), `tenant_bank_account` (string, nullable), `tenant_bank_verified` (boolean, default false), `tenant_bank_verified_at` (datetime, nullable)
- `Unit` table: add `tenant_name` (string, nullable) — used for ownership verification match

**New Features:**
- Unit detail page gains a "Tenant Bank Account" section with routing number, account number (masked), and verification status badge (verified/unverified)
- "Verify Account" button triggers Account Validation API call matching tenant name + bank details
- Verification result stored: match score (0-100), account status, overall result
- ACH rent collection (Phase 3) is blocked if `tenant_bank_verified` is false

**New Routes:**
- `POST /units/<id>/tenant/bank` — save tenant bank details (routing, account, name)
- `POST /units/<id>/tenant/verify` — call Account Validation API, store result
- `GET /units/<id>/tenant/bank` — return tenant bank info with verification status

---

### Phase 3: ACH Origination — Collect Rent via ACH

**Key Product:** ACH Origination API (SEC code: WEB — online-authorized consumer payments)

**Purpose:** Instead of manually recording rent payments, the property manager initiates an ACH debit (pull) from the tenant's verified bank account. The payment is routed to the unit's VAM sub-account.

**Data Model Changes:**
- `Payment` table: add `ach_trace_number` (string, nullable) — ACH trace for tracking
- `Payment` table: add `ach_par_number` (string, nullable) — Payment Assigned Reference
- `Payment` table: add `ach_status` (string, nullable) — "initiated", "collected", "settled", "returned"
- `Payment` table: modify `method` to include "ach_debit" as a valid value
- `Payment` table: add `initiated_at` (datetime, nullable) — when ACH was submitted
- `Payment` table: add `settled_at` (datetime, nullable) — when funds actually arrived

**New Features:**
- Unit detail page gains an "Initiate ACH Rent Collection" button (visible only if tenant bank is verified)
- Button pre-fills amount from unit's `monthly_rent`, allows override
- On submit: creates Payment record with status "initiated", calls ACH Origination API with SEC=WEB, creditDebitCode=debit
- Same-day ACH option (checkbox) for collections before 3 PM EST
- Payment row in tables shows `ach_status` badge alongside existing status
- "Undo" capability: if ACH was submitted within ~10 minutes, allow cancellation via ACH undo endpoint

**New Routes:**
- `POST /units/<id>/payments/ach` — initiate ACH debit for rent collection. Body: `{ amount, same_day: bool }`
- `POST /payments/<id>/ach/undo` — cancel an ACH payment within the undo window

---

### Phase 4: ACH Inquiry — Track Payment Status

**Key Product:** ACH Inquiry API

**Purpose:** After initiating an ACH rent collection, track its status through the banking system — from initiated through collected/settled/returned.

**Data Model Changes:**
- No new tables. Updates `ach_status` on existing `Payment` records.

**New Features:**
- Payment detail view shows real-time ACH status pulled from ACH Inquiry API (by PAR number or trace number)
- Payments list page adds an "ACH Status" column showing latest status for ACH payments
- "Refresh Status" button on individual payment triggers ACH Inquiry detail lookup
- If a payment is returned (e.g., insufficient funds), the `ach_status` updates to "returned" and the payment `status` reverts to "outstanding"
- Dashboard shows count of "pending ACH" and "returned ACH" payments

**New Routes:**
- `GET /payments/<id>/ach/status` — query ACH Inquiry for current payment status
- `GET /payments/ach/pending` — list all payments with ach_status "initiated" or "collected" (not yet settled)

---

### Phase 5: Reporting — Intraday & Previous Day

**Key Product:** Intraday Reporting API + Previous Day Reporting API

**Purpose:** Pull real-time and historical banking data for each unit's VAM sub-account. Replace the current "calculated from app data" reports with bank-sourced truth.

**Data Model Changes:**
- No permanent model changes. Report data is fetched live from Key APIs.
- Optional: `ReportCache` table for caching previous-day data: `id`, `unit_id`, `report_date`, `data` (JSON), `fetched_at`

**New Features:**
- **Intraday dashboard widget:** Real-time balance for each unit's VAM account (current ledger balance, available balance). Replaces the current "calculated outstanding" with bank balance.
- **Previous Day report page:** For any selected date (up to 24 months back, 90-day range max), show per-unit: opening balance, credits, debits, closing balance, transaction count.
- **Unit detail → "Bank Activity" tab:** Shows real transactions from the VAM sub-account (deposits, ACH credits/debits, wire activity) — sourced from Previous Day API.
- **Reconciliation report:** Side-by-side comparison: "App says collected $X" vs "Bank says received $X" for each unit. Highlights discrepancies.

**New Routes:**
- `GET /reports/intraday` — current-day balances for all unit VAM accounts
- `GET /reports/previous-day?date=YYYY-MM-DD` — prior-day summary for all unit VAM accounts
- `GET /units/<id>/bank-activity?from=YYYY-MM-DD&to=YYYY-MM-DD` — transaction list from Previous Day API for a single unit
- `GET /reports/reconciliation?month=YYYY-MM` — app-vs-bank reconciliation report

---

### Phase 6: Webhooks — Real-Time Payment Notifications

**Key Product:** KeyBank Webhooks (ACH alert code AL00906)

**Purpose:** Instead of polling ACH Inquiry for payment status, receive push notifications when ACH payments are collected, settled, or returned.

**Data Model Changes:**
- New table `WebhookEvent`: `id`, `alert_code`, `alert_guid` (unique from Key), `event_type`, `payload` (JSON), `processed` (boolean), `received_at`, `processed_at`

**New Features:**
- Webhook receiver endpoint accepts Key's HTTP POST with `alertNotificationRequest` payload
- On ACH status change (AL00906): automatically update Payment record's `ach_status` and `settled_at`
- On ACH return: automatically mark payment as "returned", create a notification for the property manager
- Dashboard shows a "Recent Activity" feed sourced from webhook events
- Webhook event log page (admin): shows all received webhooks with timestamp, type, and processing status

**New Routes:**
- `POST /webhooks/key` — receiver endpoint for KeyBank webhook POST. Validates, logs, and processes events.
- `GET /webhooks/log` — admin view of all received webhook events

---

### Phase 7: Check Services — Check Image Retrieval

**Key Product:** Check Image Retrieval API

**Purpose:** For tenants who pay rent by check, retrieve the check image and metadata after processing. Useful for dispute resolution and record-keeping.

**Data Model Changes:**
- `Payment` table: add `check_number` (string, nullable)
- `Payment` table: add `check_image_front` (string/blob, nullable) — base64 image or file path
- `Payment` table: add `check_image_back` (string/blob, nullable)

**New Features:**
- For payments with method "check": payment detail page shows "View Check Image" button
- Button calls Check Image Retrieval API (requires account number, check number, amount, date)
- Displays front and back check images inline
- Images are cached after first retrieval so subsequent views don't re-call the API

**New Routes:**
- `GET /payments/<id>/check-image` — fetch and return check image for a check payment

---

### Integration Phase Summary

| Phase | Key Product | What It Adds to RentFlow |
|-------|------------|--------------------------|
| 1 | KeyVAM | Virtual sub-account per rental unit |
| 2 | Account Validation | Verify tenant bank accounts before ACH |
| 3 | ACH Origination (WEB) | Collect rent via ACH debit from tenant |
| 4 | ACH Inquiry | Track ACH payment status (settled/returned) |
| 5 | Intraday + Previous Day | Real-time balances, bank-sourced reports, reconciliation |
| 6 | Webhooks | Push notifications for payment events |
| 7 | Check Image Retrieval | View processed check images |

---

## Run Instructions

```bash
cd rentflow
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python seed.py
python app.py
# App available at http://localhost:5000
```
