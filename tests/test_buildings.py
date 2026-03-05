# B-01
def test_building_detail_loads(client, seeded_db):
    response = client.get('/buildings/1')
    assert response.status_code == 200
    assert 'Elm Street Apartments' in response.data.decode()


# B-02
def test_building_shows_units(client, seeded_db):
    html = client.get('/buildings/1').data.decode()
    assert '1A' in html
    assert '1B' in html
    assert '2A' in html
    assert 'James Cooper' in html


# B-03
def test_building_shows_payment_status(client, seeded_db):
    html = client.get('/buildings/2').data.decode()
    assert 'Pending' in html  # Angela Torres's March payment is pending


# B-04
def test_building_not_found(client, seeded_db):
    response = client.get('/buildings/999')
    assert response.status_code == 404
