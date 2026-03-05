from flask import Blueprint, render_template
from models import Building, Payment
from app import db
from datetime import date

bp = Blueprint('buildings', __name__)


@bp.route('/buildings/<int:id>')
def building_detail(id):
    building = Building.query.get_or_404(id)

    today = date.today()
    current_year = today.year
    current_month = today.month

    unit_data = []
    for unit in building.units:
        tenant = unit.tenant
        status = 'none'
        if tenant:
            # Find payment for this tenant in the current month
            payment = Payment.query.filter(
                Payment.tenant_id == tenant.id,
                db.extract('year', Payment.payment_date) == current_year,
                db.extract('month', Payment.payment_date) == current_month
            ).first()
            if payment:
                status = payment.status
        unit_data.append({
            'unit': unit,
            'tenant': tenant,
            'status': status
        })

    return render_template('building_detail.html',
                           building=building,
                           unit_data=unit_data)
