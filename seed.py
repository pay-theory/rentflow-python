from models import Building, Unit, Tenant, Payment
from datetime import date


def seed_data(db):
    """Insert seed data into the database. Caller must provide app context."""
    # Buildings
    b1 = Building(id=1, name='Elm Street Apartments', address='742 Elm Street, Springfield, IL 62701')
    b2 = Building(id=2, name='Oak Park Residences', address='318 Oak Park Drive, Springfield, IL 62702')
    db.session.add_all([b1, b2])
    db.session.flush()

    # Units
    u1 = Unit(id=1, building_id=1, unit_number='1A', monthly_rent=1200.00)
    u2 = Unit(id=2, building_id=1, unit_number='1B', monthly_rent=1100.00)
    u3 = Unit(id=3, building_id=1, unit_number='2A', monthly_rent=1350.00)
    u4 = Unit(id=4, building_id=2, unit_number='101', monthly_rent=950.00)
    u5 = Unit(id=5, building_id=2, unit_number='102', monthly_rent=950.00)
    u6 = Unit(id=6, building_id=2, unit_number='103', monthly_rent=1050.00)
    db.session.add_all([u1, u2, u3, u4, u5, u6])
    db.session.flush()

    # Tenants
    t1 = Tenant(id=1, unit_id=1, first_name='James', last_name='Cooper',
                email='james.cooper@email.com',
                lease_start=date(2025, 6, 1), lease_end=date(2026, 5, 31))
    t2 = Tenant(id=2, unit_id=2, first_name='Priya', last_name='Sharma',
                email='priya.sharma@email.com',
                lease_start=date(2025, 8, 1), lease_end=date(2026, 7, 31))
    t3 = Tenant(id=3, unit_id=3, first_name='David', last_name='Kim',
                email='david.kim@email.com',
                lease_start=date(2025, 3, 1), lease_end=date(2026, 2, 28))
    t4 = Tenant(id=4, unit_id=4, first_name='Angela', last_name='Torres',
                email='angela.torres@email.com',
                lease_start=date(2025, 9, 1), lease_end=date(2026, 8, 31))
    t5 = Tenant(id=5, unit_id=5, first_name='Marcus', last_name='Johnson',
                email='marcus.johnson@email.com',
                lease_start=date(2025, 11, 1), lease_end=date(2026, 10, 31))
    t6 = Tenant(id=6, unit_id=6, first_name='Sarah', last_name='Chen',
                email='sarah.chen@email.com',
                lease_start=date(2025, 7, 1), lease_end=date(2026, 6, 30))
    db.session.add_all([t1, t2, t3, t4, t5, t6])
    db.session.flush()

    # Payments (18 total - 3 per tenant)
    payments = [
        Payment(id=1, tenant_id=1, amount=1200.00, payment_date=date(2026, 1, 1), method='check', status='received', notes=None),
        Payment(id=2, tenant_id=1, amount=1200.00, payment_date=date(2026, 2, 1), method='check', status='received', notes=None),
        Payment(id=3, tenant_id=1, amount=1200.00, payment_date=date(2026, 3, 1), method='check', status='received', notes=None),
        Payment(id=4, tenant_id=2, amount=1100.00, payment_date=date(2026, 1, 1), method='transfer', status='received', notes=None),
        Payment(id=5, tenant_id=2, amount=1100.00, payment_date=date(2026, 2, 1), method='transfer', status='received', notes=None),
        Payment(id=6, tenant_id=2, amount=1100.00, payment_date=date(2026, 3, 1), method='transfer', status='received', notes=None),
        Payment(id=7, tenant_id=3, amount=1350.00, payment_date=date(2026, 1, 1), method='transfer', status='received', notes=None),
        Payment(id=8, tenant_id=3, amount=1350.00, payment_date=date(2026, 2, 15), method='transfer', status='late', notes='Paid 2 weeks late'),
        Payment(id=9, tenant_id=3, amount=1350.00, payment_date=date(2026, 3, 1), method='transfer', status='received', notes=None),
        Payment(id=10, tenant_id=4, amount=950.00, payment_date=date(2026, 1, 1), method='cash', status='received', notes=None),
        Payment(id=11, tenant_id=4, amount=950.00, payment_date=date(2026, 2, 1), method='cash', status='received', notes=None),
        Payment(id=12, tenant_id=4, amount=950.00, payment_date=date(2026, 3, 1), method='cash', status='pending', notes='Not yet confirmed'),
        Payment(id=13, tenant_id=5, amount=950.00, payment_date=date(2026, 1, 1), method='check', status='received', notes=None),
        Payment(id=14, tenant_id=5, amount=950.00, payment_date=date(2026, 2, 1), method='check', status='received', notes=None),
        Payment(id=15, tenant_id=5, amount=950.00, payment_date=date(2026, 3, 1), method='check', status='received', notes=None),
        Payment(id=16, tenant_id=6, amount=1050.00, payment_date=date(2026, 1, 1), method='transfer', status='received', notes=None),
        Payment(id=17, tenant_id=6, amount=1050.00, payment_date=date(2026, 2, 1), method='transfer', status='received', notes=None),
        Payment(id=18, tenant_id=6, amount=1050.00, payment_date=date(2026, 3, 1), method='transfer', status='received', notes=None),
    ]
    db.session.add_all(payments)
    db.session.commit()

    print(f"Seeded: {Building.query.count()} buildings, "
          f"{Unit.query.count()} units, "
          f"{Tenant.query.count()} tenants, "
          f"{Payment.query.count()} payments")


if __name__ == '__main__':
    from app import create_app, db as app_db
    app = create_app({'SQLALCHEMY_DATABASE_URI': 'sqlite:///rentflow.db'})
    with app.app_context():
        app_db.drop_all()
        app_db.create_all()
        seed_data(app_db)
