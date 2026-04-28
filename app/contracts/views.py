from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.contracts import contracts
from app.models import Contract, Provider, db
from app.contracts.forms import ContractForm
from app.forms import ActionForm
from datetime import datetime, date as dt_date

@contracts.route('/')
@login_required
def list():
    contracts_list = Contract.query.order_by(Contract.created_at.desc()).all()
    return render_template('contracts/list.html', contracts=contracts_list)

@contracts.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = ContractForm()
    form.provider_id.choices = [(p.id, p.name) for p in Provider.query.filter_by(status='approved').all()]
    
    if form.validate_on_submit():
        try:
            contract = Contract(
                contract_code=form.contract_code.data,
                provider_id=form.provider_id.data,
                title=form.title.data,
                contract_type=form.contract_type.data,
                content=form.content.data,
                start_date=form.start_date.data,
                end_date=form.end_date.data,
                amount=form.amount.data,
                payment_terms=form.payment_terms.data,
                status='draft'
            )
            db.session.add(contract)
            db.session.commit()
            flash('合同创建成功！', 'success')
            return redirect(url_for('contracts.list'))
        except Exception as e:
            db.session.rollback()
            flash(f'创建失败：{str(e)}', 'danger')
    
    return render_template('contracts/form.html', form=form, title='新增合同')

@contracts.route('/<int:id>')
@login_required
def view(id):
    contract = Contract.query.get_or_404(id)
    action_form = ActionForm()
    return render_template('contracts/view.html', contract=contract, action_form=action_form)

@contracts.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    contract = Contract.query.get_or_404(id)
    form = ContractForm(obj=contract)
    form.provider_id.choices = [(p.id, p.name) for p in Provider.query.filter_by(status='approved').all()]
    
    if form.validate_on_submit():
        try:
            form.populate_obj(contract)
            contract.updated_at = datetime.utcnow()
            db.session.commit()
            flash('合同信息更新成功！', 'success')
            return redirect(url_for('contracts.view', id=contract.id))
        except Exception as e:
            db.session.rollback()
            flash(f'更新失败：{str(e)}', 'danger')
    
    return render_template('contracts/form.html', form=form, 
                          title='编辑合同', contract=contract)

@contracts.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve(id):
    form = ActionForm()
    if form.validate_on_submit():
        try:
            contract = Contract.query.get_or_404(id)
            contract.status = 'active'
            contract.approved_by = current_user.id
            contract.approved_at = datetime.utcnow()
            db.session.commit()
            flash('合同已审批通过！', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'操作失败：{str(e)}', 'danger')
    return redirect(url_for('contracts.view', id=id))

@contracts.route('/<int:id>/terminate', methods=['POST'])
@login_required
def terminate(id):
    form = ActionForm()
    if form.validate_on_submit():
        try:
            contract = Contract.query.get_or_404(id)
            contract.status = 'terminated'
            contract.updated_at = datetime.utcnow()
            db.session.commit()
            flash('合同已终止！', 'warning')
        except Exception as e:
            db.session.rollback()
            flash(f'操作失败：{str(e)}', 'danger')
    return redirect(url_for('contracts.view', id=id))

@contracts.route('/<int:id>/renew', methods=['GET', 'POST'])
@login_required
def renew(id):
    contract = Contract.query.get_or_404(id)
    action_form = ActionForm()
    
    if request.method == 'POST':
        try:
            start_date_str = request.form.get('start_date')
            end_date_str = request.form.get('end_date')
            amount_str = request.form.get('amount')
            
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else None
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else None
            amount = float(amount_str) if amount_str and amount_str.strip() else contract.amount
            
            new_contract = Contract(
                contract_code=f"{contract.contract_code}_R{datetime.now().strftime('%Y%m%d')}",
                provider_id=contract.provider_id,
                title=f"{contract.title} (续签)",
                contract_type=contract.contract_type,
                content=contract.content,
                start_date=start_date,
                end_date=end_date,
                amount=amount,
                payment_terms=contract.payment_terms,
                status='draft'
            )
            db.session.add(new_contract)
            db.session.commit()
            flash('续签合同创建成功！', 'success')
            return redirect(url_for('contracts.view', id=new_contract.id))
        except Exception as e:
            db.session.rollback()
            flash(f'创建续签合同失败：{str(e)}', 'danger')
    
    return render_template('contracts/renew.html', contract=contract, action_form=action_form, now=datetime.now())

@contracts.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    form = ActionForm()
    if form.validate_on_submit():
        try:
            contract = Contract.query.get_or_404(id)
            db.session.delete(contract)
            db.session.commit()
            flash('合同已删除！', 'success')
            return redirect(url_for('contracts.list'))
        except Exception as e:
            db.session.rollback()
            flash(f'删除失败：{str(e)}', 'danger')
    return redirect(url_for('contracts.view', id=id))
