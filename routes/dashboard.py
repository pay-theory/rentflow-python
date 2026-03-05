from flask import Blueprint, render_template
from models import Building, Unit, Payment
from app import db
from sqlalchemy import func
from datetime import date

bp = Blueprint('dashboard', __name__)


@bp.route('/')
def index():
    today = date.today()
    current_year = today.year
    current_month = today.month

    # Total expected = sum of all unit.monthly_rent
    expected = db.session.query(func.sum(Unit.monthly_rent)).scalar() or 0

    # Total received = sum of payments where status='received' in current month
    received = db.session.query(func.sum(Payment.amount)).filter(
        Payment.status == 'received',
        db.extract('year', Payment.payment_date) == current_year,
        db.extract('month', Payment.payment_date) == current_month
    ).scalar() or 0

    outstanding = float(expected) - float(received)
    buildings = Building.query.all()

    return render_template('dashboard.html',
                           expected=float(expected),
                           received=float(received),
                           outstanding=outstanding,
                           buildings=buildings)
