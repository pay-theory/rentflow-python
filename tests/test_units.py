# U-01
def test_unit_detail_loads(client, seeded_db):
    response = client.get('/units/1')
    assert response.status_code == 200
    assert '1A' in response.data.decode()


# U-02
def test_unit_shows_tenant_info(client, seeded_db):
    html = client.get('/units/1').data.decode()
    assert 'James Cooper' in html
    assert 'james.cooper@email.com' in html
    assert '2025-06-01' in html


# U-03
def test_unit_shows_payment_history(client, seeded_db):
    html = client.get('/units/1').data.decode()
    assert '1,200.00' in html
    assert '2026-03-01' in html
    assert 'check' in html


# U-04
def test_unit_not_found(client, seeded_db):
    response = client.get('/units/999')
    assert response.status_code == 404
