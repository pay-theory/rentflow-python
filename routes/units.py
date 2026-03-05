from flask import Blueprint, render_template
from models import Unit

bp = Blueprint('units', __name__)


@bp.route('/units/<int:id>')
def unit_detail(id):
    unit = Unit.query.get_or_404(id)
    tenant = unit.tenant
    payments = tenant.payments if tenant else []

    return render_template('unit_detail.html',
                           unit=unit,
                           tenant=tenant,
                           payments=payments)
