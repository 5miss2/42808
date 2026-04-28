from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.workorders import workorders
from app.models import WorkOrder, Provider, Contract, Personnel, db
from app.workorders.forms import WorkOrderForm
from datetime import datetime

@workorders.route('/')
@login_required
def list():
    work_orders = WorkOrder.query.order_by(WorkOrder.created_at.desc()).all()
    return render_template('workorders/list.html', work_orders=work_orders)

@workorders.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = WorkOrderForm()
    form.provider_id.choices = [(p.id, p.name) for p in Provider.query.filter_by(status='approved').all()]
    form.contract_id.choices = [(0, '请先选择服务商')]
    form.personnel_id.choices = [(0, '请先选择服务商')]
    
    if form.validate_on_submit():
        work_order = WorkOrder(
            order_code=form.order_code.data,
            provider_id=form.provider_id.data,
            contract_id=form.contract_id.data if form.contract_id.data != 0 else None,
            personnel_id=form.personnel_id.data if form.personnel_id.data != 0 else None,
            title=form.title.data,
            description=form.description.data,
            work_type=form.work_type.data,
            location=form.location.data,
            priority=form.priority.data,
            status='pending',
            plan_start_date=form.plan_start_date.data,
            plan_end_date=form.plan_end_date.data
        )
        db.session.add(work_order)
        db.session.commit()
        flash('服务派单创建成功！', 'success')
        return redirect(url_for('workorders.list'))
    
    return render_template('workorders/form.html', form=form, title='新增派单')

@workorders.route('/<int:id>')
@login_required
def view(id):
    work_order = WorkOrder.query.get_or_404(id)
    return render_template('workorders/view.html', work_order=work_order)

@workorders.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    work_order = WorkOrder.query.get_or_404(id)
    form = WorkOrderForm(obj=work_order)
    form.provider_id.choices = [(p.id, p.name) for p in Provider.query.filter_by(status='approved').all()]
    form.contract_id.choices = [(c.id, c.title) for c in Contract.query.filter_by(provider_id=work_order.provider_id).all()] if work_order.provider_id else [(0, '请先选择服务商')]
    form.personnel_id.choices = [(p.id, p.name) for p in Personnel.query.filter_by(provider_id=work_order.provider_id, status='active').all()] if work_order.provider_id else [(0, '请先选择服务商')]
    
    if form.validate_on_submit():
        work_order.contract_id = form.contract_id.data if form.contract_id.data != 0 else None
        work_order.personnel_id = form.personnel_id.data if form.personnel_id.data != 0 else None
        form.populate_obj(work_order)
        work_order.updated_at = datetime.utcnow()
        db.session.commit()
        flash('派单信息更新成功！', 'success')
        return redirect(url_for('workorders.view', id=work_order.id))
    
    return render_template('workorders/form.html', form=form, 
                          title='编辑派单', work_order=work_order)

@workorders.route('/<int:id>/assign', methods=['POST'])
@login_required
def assign(id):
    work_order = WorkOrder.query.get_or_404(id)
    personnel_id = request.form.get('personnel_id')
    if personnel_id:
        work_order.personnel_id = int(personnel_id)
    work_order.status = 'in_progress'
    work_order.assigned_by = current_user.id
    work_order.assigned_at = datetime.utcnow()
    work_order.actual_start_date = datetime.utcnow()
    db.session.commit()
    flash('派单已分配！', 'success')
    return redirect(url_for('workorders.view', id=work_order.id))

@workorders.route('/<int:id>/complete', methods=['POST'])
@login_required
def complete(id):
    work_order = WorkOrder.query.get_or_404(id)
    work_order.status = 'completed'
    work_order.completed_by = current_user.id
    work_order.completed_at = datetime.utcnow()
    work_order.actual_end_date = datetime.utcnow()
    work_order.result_description = request.form.get('result_description', '')
    db.session.commit()
    flash('派单已完成！', 'success')
    return redirect(url_for('workorders.view', id=work_order.id))

@workorders.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    work_order = WorkOrder.query.get_or_404(id)
    db.session.delete(work_order)
    db.session.commit()
    flash('派单已删除！', 'success')
    return redirect(url_for('workorders.list'))
