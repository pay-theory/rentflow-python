from datetime import date
from app import db
from models import Building, Unit, Tenant, Payment


# M-01
def test_create_building(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        result = Building.query.first()
        assert result is not None
        assert result.name == 'Test Building'
        assert result.address == '123 Test St'
        assert result.id is not None


# M-02
def test_create_unit(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        unit = Unit(building_id=building.id, unit_number='1A', monthly_rent=1000.00)
        db.session.add(unit)
        db.session.commit()

        result = Unit.query.first()
        assert result is not None
        assert result.building_id == building.id
        assert float(result.monthly_rent) == 1000.00


# M-03
def test_create_tenant(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        unit = Unit(building_id=building.id, unit_number='1A', monthly_rent=1000.00)
        db.session.add(unit)
        db.session.commit()

        tenant = Tenant(
            unit_id=unit.id,
            first_name='John',
            last_name='Doe',
            email='john.doe@email.com',
            lease_start=date(2025, 1, 1),
            lease_end=date(2025, 12, 31)
        )
        db.session.add(tenant)
        db.session.commit()

        result = Tenant.query.first()
        assert result is not None
        assert result.first_name == 'John'
        assert result.last_name == 'Doe'
        assert result.email == 'john.doe@email.com'
        assert result.lease_start == date(2025, 1, 1)
        assert result.lease_end == date(2025, 12, 31)


# M-04
def test_create_payment(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        unit = Unit(building_id=building.id, unit_number='1A', monthly_rent=1000.00)
        db.session.add(unit)
        db.session.commit()

        tenant = Tenant(
            unit_id=unit.id, first_name='John', last_name='Doe',
            email='john@email.com',
            lease_start=date(2025, 1, 1), lease_end=date(2025, 12, 31)
        )
        db.session.add(tenant)
        db.session.commit()

        payment = Payment(
            tenant_id=tenant.id, amount=1000.00,
            payment_date=date(2026, 3, 1),
            method='check', status='received', notes=None
        )
        db.session.add(payment)
        db.session.commit()

        result = Payment.query.first()
        assert result is not None
        assert float(result.amount) == 1000.00
        assert result.payment_date == date(2026, 3, 1)
        assert result.method == 'check'
        assert result.status == 'received'
        assert result.notes is None


# M-05
def test_building_units_relationship(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        unit1 = Unit(building_id=building.id, unit_number='1A', monthly_rent=1000.00)
        unit2 = Unit(building_id=building.id, unit_number='1B', monthly_rent=1100.00)
        db.session.add_all([unit1, unit2])
        db.session.commit()

        assert len(building.units) == 2


# M-06
def test_unit_tenant_relationship(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        unit = Unit(building_id=building.id, unit_number='1A', monthly_rent=1000.00)
        db.session.add(unit)
        db.session.commit()

        tenant = Tenant(
            unit_id=unit.id, first_name='John', last_name='Doe',
            email='john@email.com',
            lease_start=date(2025, 1, 1), lease_end=date(2025, 12, 31)
        )
        db.session.add(tenant)
        db.session.commit()

        assert unit.tenant is not None
        assert unit.tenant.first_name == 'John'


# M-07
def test_tenant_payments_relationship(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        unit = Unit(building_id=building.id, unit_number='1A', monthly_rent=1000.00)
        db.session.add(unit)
        db.session.commit()

        tenant = Tenant(
            unit_id=unit.id, first_name='John', last_name='Doe',
            email='john@email.com',
            lease_start=date(2025, 1, 1), lease_end=date(2025, 12, 31)
        )
        db.session.add(tenant)
        db.session.commit()

        p1 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 1, 1), method='check', status='received')
        p2 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 2, 1), method='check', status='received')
        p3 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 3, 1), method='check', status='received')
        db.session.add_all([p1, p2, p3])
        db.session.commit()

        assert len(tenant.payments) == 3


# M-08
def test_payment_status_values(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        unit = Unit(building_id=building.id, unit_number='1A', monthly_rent=1000.00)
        db.session.add(unit)
        db.session.commit()

        tenant = Tenant(
            unit_id=unit.id, first_name='John', last_name='Doe',
            email='john@email.com',
            lease_start=date(2025, 1, 1), lease_end=date(2025, 12, 31)
        )
        db.session.add(tenant)
        db.session.commit()

        p1 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 1, 1), method='check', status='received')
        p2 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 2, 1), method='check', status='pending')
        p3 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 3, 1), method='check', status='late')
        db.session.add_all([p1, p2, p3])
        db.session.commit()

        assert Payment.query.count() == 3


# M-09
def test_payment_method_values(app):
    with app.app_context():
        building = Building(name='Test Building', address='123 Test St')
        db.session.add(building)
        db.session.commit()

        unit = Unit(building_id=building.id, unit_number='1A', monthly_rent=1000.00)
        db.session.add(unit)
        db.session.commit()

        tenant = Tenant(
            unit_id=unit.id, first_name='John', last_name='Doe',
            email='john@email.com',
            lease_start=date(2025, 1, 1), lease_end=date(2025, 12, 31)
        )
        db.session.add(tenant)
        db.session.commit()

        p1 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 1, 1), method='check', status='received')
        p2 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 2, 1), method='cash', status='received')
        p3 = Payment(tenant_id=tenant.id, amount=1000.00, payment_date=date(2026, 3, 1), method='transfer', status='received')
        db.session.add_all([p1, p2, p3])
        db.session.commit()

        assert Payment.query.count() == 3
