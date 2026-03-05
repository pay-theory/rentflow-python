from models import Payment
from app import db


# P-01
def test_payment_ledger_loads(client, seeded_db):
    response = client.get('/payments')
    assert response.status_code == 200


# P-02
def test_payment_ledger_lists_payments(client, seeded_db):
    html = client.get('/payments').data.decode()
    assert '1,200.00' in html  # James Cooper's payments
    assert '2026-03-01' in html


# P-03
def test_payment_ledger_sorted_by_date(client, seeded_db):
    html = client.get('/payments').data.decode()
    # Find positions of dates - newest (2026-03-01) should appear before oldest (2026-01-01)
    pos_march = html.find('2026-03-01')
    pos_jan = html.find('2026-01-01')
    assert pos_march < pos_jan  # March appears first (newest first)


# P-04
def test_payment_ledger_filter_by_status(client, seeded_db):
    html = client.get('/payments?status=late').data.decode()
    assert 'David Kim' in html


# P-05
def test_create_payment_form_loads(client, seeded_db):
    response = client.get('/payments/new')
    assert response.status_code == 200
    html = response.data.decode()
    assert 'tenant_id' in html
    assert 'amount' in html
    assert '<form' in html


# P-06
def test_create_payment_success(client, seeded_db, app):
    response = client.post('/payments', data={
        'tenant_id': '1',
        'amount': '1200.00',
        'payment_date': '2026-04-01',
        'method': 'check',
        'status': 'received'
    }, follow_redirects=False)
    assert response.status_code == 302

    with app.app_context():
        assert Payment.query.count() == 19


# P-07
def test_create_payment_missing_tenant(client, seeded_db, app):
    response = client.post('/payments', data={
        'amount': '1200.00',
        'payment_date': '2026-04-01',
        'method': 'check',
        'status': 'received'
    })
    assert response.status_code == 200
    assert 'Please select a tenant' in response.data.decode()

    with app.app_context():
        assert Payment.query.count() == 18


# P-08
def test_create_payment_invalid_amount(client, seeded_db, app):
    response = client.post('/payments', data={
        'tenant_id': '1',
        'amount': '0',
        'payment_date': '2026-04-01',
        'method': 'check',
        'status': 'received'
    })
    assert response.status_code == 200
    assert 'Amount must be greater than zero' in response.data.decode()

    with app.app_context():
        assert Payment.query.count() == 18


# P-09
def test_create_payment_negative_amount(client, seeded_db, app):
    response = client.post('/payments', data={
        'tenant_id': '1',
        'amount': '-100',
        'payment_date': '2026-04-01',
        'method': 'check',
        'status': 'received'
    })
    assert response.status_code == 200
    assert 'Amount must be greater than zero' in response.data.decode()

    with app.app_context():
        assert Payment.query.count() == 18
