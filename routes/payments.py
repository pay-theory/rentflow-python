from flask import Blueprint, render_template, request, redirect, url_for
from models import Payment, Tenant, Unit, Building
from app import db
from datetime import datetime

bp = Blueprint('payments', __name__)


@bp.route('/payments')
def payment_ledger():
    status_filter = request.args.get('status')

    query = Payment.query.join(Tenant).join(Unit).join(Building)

    if status_filter in ('received', 'pending', 'late'):
        query = query.filter(Payment.status == status_filter)

    payments = query.order_by(Payment.payment_date.desc()).all()

    return render_template('payments.html',
                           payments=payments,
                           current_filter=status_filter or '')


@bp.route('/payments/new')
def new_payment():
    tenants = Tenant.query.join(Unit).all()
    return render_template('payment_form.html',
                           tenants=tenants,
                           errors=[],
                           form_data={})


@bp.route('/payments', methods=['POST'])
def create_payment():
    errors = []
    form_data = request.form.to_dict()

    # Validation rule 1: tenant_id must be present and reference existing tenant
    tenant_id = request.form.get('tenant_id')
    tenant = None
    if not tenant_id:
        errors.append('Please select a tenant.')
    else:
        try:
            tenant = db.session.get(Tenant, int(tenant_id))
            if tenant is None:
                errors.append('Please select a tenant.')
        except (ValueError, TypeError):
            errors.append('Please select a tenant.')

    # Validation rule 2: amount must be present and > 0
    amount_str = request.form.get('amount')
    amount = None
    if not amount_str:
        errors.append('Amount must be greater than zero.')
    else:
        try:
            amount = float(amount_str)
            if amount <= 0:
                errors.append('Amount must be greater than zero.')
        except (ValueError, TypeError):
            errors.append('Amount must be greater than zero.')

    # Validation rule 3: payment_date must be present and valid
    payment_date_str = request.form.get('payment_date')
    payment_date = None
    if not payment_date_str:
        errors.append('Please provide a valid date.')
    else:
        try:
            payment_date = datetime.strptime(payment_date_str, '%Y-%m-%d').date()
        except ValueError:
            errors.append('Please provide a valid date.')

    # Validation rule 4: method must be one of check, cash, transfer
    method = request.form.get('method')
    if method not in ('check', 'cash', 'transfer'):
        errors.append('Invalid payment method.')

    # Validation rule 5: status must be one of received, pending, late
    status = request.form.get('status')
    if status not in ('received', 'pending', 'late'):
        errors.append('Invalid payment status.')

    if errors:
        tenants = Tenant.query.join(Unit).all()
        return render_template('payment_form.html',
                               tenants=tenants,
                               errors=errors,
                               form_data=form_data), 200

    # Create payment
    payment = Payment(
        tenant_id=int(tenant_id),
        amount=amount,
        payment_date=payment_date,
        method=method,
        status=status,
        notes=request.form.get('notes') or None
    )
    db.session.add(payment)
    db.session.commit()

    return redirect(url_for('payments.payment_ledger')), 302
