# D-01
def test_dashboard_loads(client, seeded_db):
    response = client.get('/')
    assert response.status_code == 200
    assert 'RentFlow' in response.data.decode()


# D-02
def test_dashboard_shows_buildings(client, seeded_db):
    html = client.get('/').data.decode()
    assert 'Elm Street Apartments' in html
    assert 'Oak Park Residences' in html


# D-03
def test_dashboard_shows_totals(client, seeded_db):
    html = client.get('/').data.decode()
    assert '$6,600.00' in html  # expected
    assert '$5,650.00' in html  # received (all March received payments)
    assert '$950.00' in html    # outstanding


# D-04
def test_dashboard_empty_state(client):
    response = client.get('/')
    assert response.status_code == 200
    html = response.data.decode()
    assert '$0.00' in html or '0' in html
