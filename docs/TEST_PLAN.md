# RentFlow — Test Plan

## Testing Framework

- **Framework:** pytest 8.3.4
- **HTTP Client:** Flask test client via `app.test_client()`
- **Database:** In-memory SQLite (`sqlite:///:memory:`) for test isolation
- **Coverage:** pytest-cov 6.0.0
- **Assertion style:** Use plain `assert` statements. Check `response.status_code` and `response.data.decode()` for HTML content.

---

## Fixtures (conftest.py)

### `app` fixture (scope=function)
```python
@pytest.fixture
def app():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SECRET_KEY': 'test-secret'
    })
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()
```

### `client` fixture (scope=function)
```python
@pytest.fixture
def client(app):
    return app.test_client()
```

### `seeded_db` fixture (scope=function)
```python
@pytest.fixture
def seeded_db(app):
    with app.app_context():
        # Insert EXACTLY the seed data from SPEC.md tables.
        # Use the same IDs, values, and dates.
        # Import from seed module or inline the inserts.
        _insert_seed_data(db)
        yield db
```

The `_insert_seed_data` function must insert all 2 buildings, 6 units, 6 tenants, and 18 payments exactly as listed in SPEC.md seed data tables. Same IDs, same values, same dates.

### Important: Tests that need seeded data must use BOTH `client` AND `seeded_db` fixtures. Tests for empty state use only `client`.

---

## Test Suites

### test_models.py — Data Model Tests

All model tests use the `app` fixture (empty database) and create their own test data.

| Test ID | Test Name | Setup | Action | Assert |
|---------|-----------|-------|--------|--------|
| M-01 | test_create_building | Empty DB | Create Building(name="Test Building", address="123 Test St") and commit | Query Building, assert name == "Test Building", address == "123 Test St", id is not None |
| M-02 | test_create_unit | Create 1 building | Create Unit(building_id=building.id, unit_number="1A", monthly_rent=1000.00) | Query Unit, assert building_id matches, monthly_rent == 1000.00 |
| M-03 | test_create_tenant | Create 1 building + 1 unit | Create Tenant with all fields | Query Tenant, assert first_name, last_name, email, lease_start, lease_end all correct |
| M-04 | test_create_payment | Create building → unit → tenant | Create Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026,3,1), method="check", status="received", notes=None) | Query Payment, assert all fields match |
| M-05 | test_building_units_relationship | Create 1 building + 2 units | Access building.units | assert len(building.units) == 2 |
| M-06 | test_unit_tenant_relationship | Create building → unit → tenant | Access unit.tenant | assert unit.tenant is not None, unit.tenant.first_name matches |
| M-07 | test_tenant_payments_relationship | Create chain + 3 payments | Access tenant.payments | assert len(tenant.payments) == 3 |
| M-08 | test_payment_status_values | Create chain | Create 3 payments with status "received", "pending", "late" | All 3 commit without error, query confirms 3 records |
| M-09 | test_payment_method_values | Create chain | Create 3 payments with method "check", "cash", "transfer" | All 3 commit without error, query confirms 3 records |

### test_dashboard.py — Dashboard Route

| Test ID | Test Name | Fixtures | Action | Assert |
|---------|-----------|----------|--------|--------|
| D-01 | test_dashboard_loads | client, seeded_db | GET / | status_code == 200, "RentFlow" in response body |
| D-02 | test_dashboard_shows_buildings | client, seeded_db | GET / | "Elm Street Apartments" in body AND "Oak Park Residences" in body |
| D-03 | test_dashboard_shows_totals | client, seeded_db | GET / | "$6,600.00" in body (expected), "$5,650.00" in body (received — all March received payments), "$950.00" in body (outstanding) |
| D-04 | test_dashboard_empty_state | client (no seeded_db) | GET / | status_code == 200, "$0.00" in body or "0" in body, no errors |

### test_buildings.py — Building Detail Route

| Test ID | Test Name | Fixtures | Action | Assert |
|---------|-----------|----------|--------|--------|
| B-01 | test_building_detail_loads | client, seeded_db | GET /buildings/1 | status_code == 200, "Elm Street Apartments" in body |
| B-02 | test_building_shows_units | client, seeded_db | GET /buildings/1 | "1A" in body, "1B" in body, "2A" in body, "James Cooper" in body |
| B-03 | test_building_shows_payment_status | client, seeded_db | GET /buildings/2 | "Pending" in body (Angela Torres's March payment is pending) |
| B-04 | test_building_not_found | client, seeded_db | GET /buildings/999 | status_code == 404 |

### test_units.py — Unit Detail Route

| Test ID | Test Name | Fixtures | Action | Assert |
|---------|-----------|----------|--------|--------|
| U-01 | test_unit_detail_loads | client, seeded_db | GET /units/1 | status_code == 200, "1A" in body |
| U-02 | test_unit_shows_tenant_info | client, seeded_db | GET /units/1 | "James Cooper" in body, "james.cooper@email.com" in body, "2025-06-01" in body |
| U-03 | test_unit_shows_payment_history | client, seeded_db | GET /units/1 | "1,200.00" in body, "2026-03-01" in body, "check" in body |
| U-04 | test_unit_not_found | client, seeded_db | GET /units/999 | status_code == 404 |

### test_payments.py — Payment Routes

| Test ID | Test Name | Fixtures | Action | Assert |
|---------|-----------|----------|--------|--------|
| P-01 | test_payment_ledger_loads | client, seeded_db | GET /payments | status_code == 200 |
| P-02 | test_payment_ledger_lists_payments | client, seeded_db | GET /payments | "1,200.00" in body (James Cooper's payments), "2026-03-01" in body |
| P-03 | test_payment_ledger_sorted_by_date | client, seeded_db | GET /payments | Find all date strings in body; first occurrence of a date should be "2026-03-01" (newest first) |
| P-04 | test_payment_ledger_filter_by_status | client, seeded_db | GET /payments?status=late | "late" in body (case-insensitive), "David Kim" in body, "pending" NOT the primary results (verify only late payments' data appears OR that status filter is applied in query) |
| P-05 | test_create_payment_form_loads | client, seeded_db | GET /payments/new | status_code == 200, "tenant_id" in body, "amount" in body, `<form` in body |
| P-06 | test_create_payment_success | client, seeded_db | POST /payments with data: tenant_id=1, amount=1200.00, payment_date=2026-04-01, method=check, status=received | status_code == 302 (redirect). Follow redirect: GET /payments returns the new payment. Query DB: Payment count == 19. |
| P-07 | test_create_payment_missing_tenant | client, seeded_db | POST /payments with data: amount=1200.00, payment_date=2026-04-01, method=check, status=received (NO tenant_id) | status_code == 200 (re-rendered form), "Please select a tenant" in body, DB payment count still 18 |
| P-08 | test_create_payment_invalid_amount | client, seeded_db | POST /payments with data: tenant_id=1, amount=0, payment_date=2026-04-01, method=check, status=received | status_code == 200, "Amount must be greater than zero" in body, DB count still 18 |
| P-09 | test_create_payment_negative_amount | client, seeded_db | POST /payments with data: tenant_id=1, amount=-100, payment_date=2026-04-01, method=check, status=received | status_code == 200, "Amount must be greater than zero" in body, DB count still 18 |

### test_reports.py — Reports Route

| Test ID | Test Name | Fixtures | Action | Assert |
|---------|-----------|----------|--------|--------|
| R-01 | test_reports_page_loads | client, seeded_db | GET /reports | status_code == 200, "Rent Collection by Building" in body |
| R-02 | test_reports_shows_building_summary | client, seeded_db | GET /reports | "Elm Street" in body, "Oak Park" in body, "$3,650.00" in body (Elm expected), "$2,950.00" in body (Oak expected) |
| R-03 | test_reports_shows_monthly_breakdown | client, seeded_db | GET /reports | "January" or "2026-01" in body, "$6,600.00" in body (expected per month) |
| R-04 | test_reports_empty_state | client (no seeded_db) | GET /reports | status_code == 200, no Python errors, page renders |

---

## Coverage Target

- **Line coverage:** 90%+ on `models.py`, all route files, and `app.py`
- **Branch coverage:** 80%+ (especially payment validation branches in POST /payments and status filter logic)
- Run with: `pytest --cov=. --cov-report=term-missing --cov-branch`
- Exclude from coverage: `seed.py`, `tests/`

---

## Test Commands

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=. --cov-report=term-missing --cov-branch

# Run a specific suite
pytest tests/test_payments.py -v

# Run a specific test
pytest tests/test_payments.py::test_create_payment_success -v
```

---

## KeyBank Integration Test Requirements

These tests cover the integration phases defined in SPEC.md. Each phase adds test cases for the new routes, data model changes, and business logic. The integration tool building the API calls should also build corresponding tests.

### Phase 1: KeyVAM Tests — `tests/test_vam.py`

| Test ID | Test Name | Action | Assert |
|---------|-----------|--------|--------|
| V-01 | provision_vam_account | `POST /units/1/vam/provision` | 200, unit now has `vam_account_id` (non-null), `vam_account_status` == "active" |
| V-02 | provision_already_provisioned | `POST /units/1/vam/provision` (already has VAM) | 400 or 409, account not duplicated |
| V-03 | get_vam_status | `GET /units/1/vam/status` (after provision) | 200, response includes account ID, status, balance |
| V-04 | get_vam_status_no_account | `GET /units/5/vam/status` (unit without VAM) | 404 or response with null account |
| V-05 | close_vam_account | `POST /units/1/vam/close` | 200, `vam_account_status` == "closed" |
| V-06 | close_already_closed | `POST /units/1/vam/close` (already closed) | 400, status still "closed" |
| V-07 | vam_event_logged | After provision | `VamEvent` table has record with `event_type` == "account_created" |

### Phase 2: Account Validation Tests — `tests/test_account_validation.py`

| Test ID | Test Name | Action | Assert |
|---------|-----------|--------|--------|
| AV-01 | save_tenant_bank | `POST /units/1/tenant/bank` with routing + account + name | 200, fields stored on unit |
| AV-02 | verify_tenant_bank | `POST /units/1/tenant/verify` (after bank saved) | 200, `tenant_bank_verified` == True, `tenant_bank_verified_at` non-null |
| AV-03 | verify_without_bank | `POST /units/1/tenant/verify` (no bank details saved) | 400, error message |
| AV-04 | get_tenant_bank | `GET /units/1/tenant/bank` | 200, returns bank info with verification status |

### Phase 3: ACH Origination Tests — `tests/test_ach.py`

| Test ID | Test Name | Action | Assert |
|---------|-----------|--------|--------|
| ACH-01 | initiate_ach_collection | `POST /units/1/payments/ach` with `{ amount: 1650, same_day: false }` (verified bank) | 200/201, new Payment with `method` == "ach_debit", `ach_status` == "initiated" |
| ACH-02 | ach_blocked_unverified | `POST /units/2/payments/ach` (bank not verified) | 400, "Bank account not verified" |
| ACH-03 | ach_blocked_no_vam | `POST /units/3/payments/ach` (no VAM account) | 400, "No VAM account" |
| ACH-04 | ach_undo | `POST /payments/<new_id>/ach/undo` (within window) | 200, payment `ach_status` updated |
| ACH-05 | payment_count_after_ach | After ACH-01 | DB payment count == original + 1, amount == 1650 |

### Phase 4: ACH Inquiry Tests — `tests/test_ach_inquiry.py`

| Test ID | Test Name | Action | Assert |
|---------|-----------|--------|--------|
| AI-01 | get_ach_status | `GET /payments/<ach_payment_id>/ach/status` | 200, returns status object |
| AI-02 | get_pending_ach | `GET /payments/ach/pending` | 200, list of payments with ach_status "initiated" or "collected" |

### Phase 5: Reporting Tests — `tests/test_bank_reports.py`

| Test ID | Test Name | Action | Assert |
|---------|-----------|--------|--------|
| BR-01 | get_intraday | `GET /reports/intraday` | 200, returns per-unit balance data |
| BR-02 | get_previous_day | `GET /reports/previous-day?date=2026-03-03` | 200, returns per-unit daily summary |
| BR-03 | get_unit_bank_activity | `GET /units/1/bank-activity?from=2026-01-01&to=2026-03-03` | 200, returns transaction list |
| BR-04 | get_reconciliation | `GET /reports/reconciliation?month=2026-03` | 200, returns app-vs-bank comparison |

### Phase 6: Webhook Tests — `tests/test_webhooks.py`

| Test ID | Test Name | Action | Assert |
|---------|-----------|--------|--------|
| WH-01 | receive_webhook | `POST /webhooks/key` with valid ACH settlement payload | 200, `WebhookEvent` created, payment `ach_status` updated to "settled" |
| WH-02 | receive_return_webhook | `POST /webhooks/key` with ACH return payload | 200, payment `ach_status` → "returned", payment `status` → "outstanding" |
| WH-03 | duplicate_webhook | `POST /webhooks/key` with same `alert_guid` twice | Second call: 200 but no duplicate event, idempotent |
| WH-04 | get_webhook_log | `GET /webhooks/log` | 200, returns list of webhook events |

### Phase 7: Check Image Tests — `tests/test_check_image.py`

| Test ID | Test Name | Action | Assert |
|---------|-----------|--------|--------|
| CI-01 | get_check_image | `GET /payments/<check_payment_id>/check-image` | 200, returns image data |
| CI-02 | check_image_not_check | `GET /payments/<ach_payment_id>/check-image` | 400, "Not a check payment" |

### Integration Test Summary

| Phase | Test File | Count |
|-------|-----------|-------|
| 1 - KeyVAM | test_vam.py | 7 |
| 2 - Account Validation | test_account_validation.py | 4 |
| 3 - ACH Origination | test_ach.py | 5 |
| 4 - ACH Inquiry | test_ach_inquiry.py | 2 |
| 5 - Reporting | test_bank_reports.py | 4 |
| 6 - Webhooks | test_webhooks.py | 4 |
| 7 - Check Image | test_check_image.py | 2 |
| **Total Integration** | | **28** |
