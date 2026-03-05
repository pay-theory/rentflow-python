# R-01
def test_reports_page_loads(client, seeded_db):
    response = client.get('/reports')
    assert response.status_code == 200
    assert 'Rent Collection by Building' in response.data.decode()


# R-02
def test_reports_shows_building_summary(client, seeded_db):
    html = client.get('/reports').data.decode()
    assert 'Elm Street' in html
    assert 'Oak Park' in html
    assert '$3,650.00' in html  # Elm expected
    assert '$2,950.00' in html  # Oak expected


# R-03
def test_reports_shows_monthly_breakdown(client, seeded_db):
    html = client.get('/reports').data.decode()
    # Should show month names for the last 3 months
    assert 'January' in html or '2026-01' in html
    assert '$6,600.00' in html  # expected per month


# R-04
def test_reports_empty_state(client):
    response = client.get('/reports')
    assert response.status_code == 200
