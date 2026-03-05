from flask import Blueprint, render_template
from models import Building, Unit, Payment, Tenant
from app import db
from sqlalchemy import func
from datetime import date
import calendar

bp = Blueprint('reports', __name__)


@bp.route('/reports')
def reports():
    today = date.today()
    current_year = today.year
    current_month = today.month

    # Section 1: Rent Collection by Building
    buildings = Building.query.all()
    building_data = []
    for building in buildings:
        expected = sum(float(unit.monthly_rent) for unit in building.units)

        # Get received payments for tenants in this building in current month
        received = db.session.query(func.sum(Payment.amount)).join(Tenant).join(Unit).filter(
            Unit.building_id == building.id,
            Payment.status == 'received',
            db.extract('year', Payment.payment_date) == current_year,
            db.extract('month', Payment.payment_date) == current_month
        ).scalar() or 0
        received = float(received)

        outstanding = expected - received
        rate = (received / expected * 100) if expected > 0 else 0

        building_data.append({
            'name': building.name,
            'expected': expected,
            'received': received,
            'outstanding': outstanding,
            'rate': rate
        })

    # Section 2: Monthly Collection Trend (last 3 months)
    total_expected = float(db.session.query(func.sum(Unit.monthly_rent)).scalar() or 0)

    monthly_data = []
    for i in range(2, -1, -1):
        # Calculate month going back i months
        month = current_month - i
        year = current_year
        while month <= 0:
            month += 12
            year -= 1

        month_name = calendar.month_name[month]

        received = db.session.query(func.sum(Payment.amount)).filter(
            Payment.status == 'received',
            db.extract('year', Payment.payment_date) == year,
            db.extract('month', Payment.payment_date) == month
        ).scalar() or 0
        received = float(received)

        rate = (received / total_expected * 100) if total_expected > 0 else 0

        monthly_data.append({
            'month': f'{month_name} {year}',
            'expected': total_expected,
            'received': received,
            'rate': rate
        })

    return render_template('reports.html',
                           building_data=building_data,
                           monthly_data=monthly_data)
