from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.settlements import settlements
from app.models import Settlement, Provider, Contract, WorkOrder, Attendance, Personnel, db
from app.settlements.forms import SettlementForm
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

@settlements.route('/')
@login_required
def list():
    settlements_list = Settlement.query.order_by(Settlement.created_at.desc()).all()
    return render_template('settlements/list.html', settlements=settlements_list)

@settlements.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = SettlementForm()
    form.provider_id.choices = [(p.id, p.name) for p in Provider.query.filter_by(status='approved').all()]
    form.contract_id.choices = [(0, '请先选择服务商')]
    form.work_order_id.choices = [(0, '请先选择合同')]
    
    if form.validate_on_submit():
        actual_amount = (form.total_amount.data or 0) - (form.deduction_amount.data or 0)
        
        settlement = Settlement(
            settlement_code=form.settlement_code.data,
            provider_id=form.provider_id.data,
            contract_id=form.contract_id.data if form.contract_id.data != 0 else None,
            work_order_id=form.work_order_id.data if form.work_order_id.data != 0 else None,
            period_start=form.period_start.data,
            period_end=form.period_end.data,
            total_amount=form.total_amount.data,
            deduction_amount=form.deduction_amount.data,
            actual_amount=actual_amount,
            settlement_details=form.settlement_details.data,
            remarks=form.remarks.data,
            status='draft'
        )
        db.session.add(settlement)
        db.session.commit()
        flash('费用结算单创建成功！', 'success')
        return redirect(url_for('settlements.list'))
    
    return render_template('settlements/form.html', form=form, title='新增结算')

@settlements.route('/<int:id>')
@login_required
def view(id):
    settlement = Settlement.query.get_or_404(id)
    return render_template('settlements/view.html', settlement=settlement)

@settlements.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    settlement = Settlement.query.get_or_404(id)
    form = SettlementForm(obj=settlement)
    form.provider_id.choices = [(p.id, p.name) for p in Provider.query.filter_by(status='approved').all()]
    form.contract_id.choices = [(c.id, c.title) for c in Contract.query.filter_by(provider_id=settlement.provider_id).all()] if settlement.provider_id else [(0, '请先选择服务商')]
    form.work_order_id.choices = [(w.id, w.title) for w in WorkOrder.query.filter_by(provider_id=settlement.provider_id, status='completed').all()] if settlement.provider_id else [(0, '请先选择服务商')]
    
    if form.validate_on_submit():
        actual_amount = (form.total_amount.data or 0) - (form.deduction_amount.data or 0)
        settlement.contract_id = form.contract_id.data if form.contract_id.data != 0 else None
        settlement.work_order_id = form.work_order_id.data if form.work_order_id.data != 0 else None
        form.populate_obj(settlement)
        settlement.actual_amount = actual_amount
        settlement.updated_at = datetime.utcnow()
        db.session.commit()
        flash('费用结算单更新成功！', 'success')
        return redirect(url_for('settlements.view', id=settlement.id))
    
    return render_template('settlements/form.html', form=form, 
                          title='编辑结算', settlement=settlement)

@settlements.route('/calculate', methods=['GET', 'POST'])
@login_required
def calculate():
    if request.method == 'POST':
        provider_id = request.form.get('provider_id')
        period_start = request.form.get('period_start')
        period_end = request.form.get('period_end')
        
        if not all([provider_id, period_start, period_end]):
            flash('请填写完整的计算条件。', 'warning')
            return redirect(url_for('settlements.calculate'))
        
        attendances = Attendance.query.filter(
            Attendance.personnel_id.in_(
                db.session.query(Personnel.id).filter_by(provider_id=provider_id)
            ),
            Attendance.attendance_date >= period_start,
            Attendance.attendance_date <= period_end,
            Attendance.status == 'approved'
        ).all()
        
        total_hours = sum(a.work_hours or 0 for a in attendances)
        overtime_hours = sum(a.overtime_hours or 0 for a in attendances)
        
        return render_template('settlements/calculate_result.html',
                              provider_id=provider_id,
                              period_start=period_start,
                              period_end=period_end,
                              attendances=attendances,
                              total_hours=total_hours,
                              overtime_hours=overtime_hours)
    
    providers = Provider.query.filter_by(status='approved').all()
    today = date.today()
    default_start = (today - relativedelta(months=1)).replace(day=1)
    default_end = today.replace(day=1) - timedelta(days=1)
    
    return render_template('settlements/calculate.html',
                          providers=providers,
                          default_start=default_start,
                          default_end=default_end)

@settlements.route('/<int:id>/submit', methods=['POST'])
@login_required
def submit(id):
    settlement = Settlement.query.get_or_404(id)
    settlement.status = 'pending'
    settlement.updated_at = datetime.utcnow()
    db.session.commit()
    flash('结算单已提交审批！', 'success')
    return redirect(url_for('settlements.view', id=settlement.id))

@settlements.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve(id):
    settlement = Settlement.query.get_or_404(id)
    settlement.status = 'approved'
    settlement.approved_by = current_user.id
    settlement.approved_at = datetime.utcnow()
    db.session.commit()
    flash('结算单已审批通过！', 'success')
    return redirect(url_for('settlements.view', id=settlement.id))

@settlements.route('/<int:id>/reject', methods=['POST'])
@login_required
def reject(id):
    settlement = Settlement.query.get_or_404(id)
    settlement.status = 'rejected'
    settlement.updated_at = datetime.utcnow()
    db.session.commit()
    flash('结算单已驳回！', 'warning')
    return redirect(url_for('settlements.view', id=settlement.id))

@settlements.route('/<int:id>/pay', methods=['POST'])
@login_required
def pay(id):
    settlement = Settlement.query.get_or_404(id)
    settlement.status = 'paid'
    settlement.payment_date = datetime.utcnow().date()
    settlement.updated_at = datetime.utcnow()
    db.session.commit()
    flash('结算单已标记为已付款！', 'success')
    return redirect(url_for('settlements.view', id=settlement.id))

@settlements.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    settlement = Settlement.query.get_or_404(id)
    db.session.delete(settlement)
    db.session.commit()
    flash('结算单已删除！', 'success')
    return redirect(url_for('settlements.list'))
