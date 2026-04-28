from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.personnel import personnel
from app.models import Personnel, Provider, db
from app.personnel.forms import PersonnelForm
from app.forms import ActionForm
from datetime import datetime

@personnel.route('/')
@login_required
def list():
    personnel_list = Personnel.query.order_by(Personnel.created_at.desc()).all()
    return render_template('personnel/list.html', personnel=personnel_list)

@personnel.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = PersonnelForm()
    form.provider_id.choices = [(p.id, p.name) for p in Provider.query.filter_by(status='approved').all()]
    
    if form.validate_on_submit():
        try:
            person = Personnel(
                personnel_code=form.personnel_code.data,
                provider_id=form.provider_id.data,
                name=form.name.data,
                id_card=form.id_card.data,
                gender=form.gender.data,
                birth_date=form.birth_date.data,
                phone=form.phone.data,
                email=form.email.data,
                address=form.address.data,
                position=form.position.data,
                skill_level=form.skill_level.data,
                certifications=form.certifications.data,
                status='active',
                join_date=form.join_date.data
            )
            db.session.add(person)
            db.session.commit()
            flash('人员备案成功！', 'success')
            return redirect(url_for('personnel.list'))
        except Exception as e:
            db.session.rollback()
            flash(f'备案失败：{str(e)}', 'danger')
    
    return render_template('personnel/form.html', form=form, title='新增人员')

@personnel.route('/<int:id>')
@login_required
def view(id):
    person = Personnel.query.get_or_404(id)
    action_form = ActionForm()
    return render_template('personnel/view.html', person=person, action_form=action_form)

@personnel.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    person = Personnel.query.get_or_404(id)
    form = PersonnelForm(obj=person)
    form.provider_id.choices = [(p.id, p.name) for p in Provider.query.filter_by(status='approved').all()]
    
    if form.validate_on_submit():
        try:
            form.populate_obj(person)
            person.updated_at = datetime.utcnow()
            db.session.commit()
            flash('人员信息更新成功！', 'success')
            return redirect(url_for('personnel.view', id=person.id))
        except Exception as e:
            db.session.rollback()
            flash(f'更新失败：{str(e)}', 'danger')
    
    return render_template('personnel/form.html', form=form, 
                          title='编辑人员', person=person)

@personnel.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve(id):
    form = ActionForm()
    if form.validate_on_submit():
        try:
            person = Personnel.query.get_or_404(id)
            person.status = 'active'
            person.approved_by = current_user.id
            person.approved_at = datetime.utcnow()
            db.session.commit()
            flash('人员已审核通过！', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'操作失败：{str(e)}', 'danger')
    return redirect(url_for('personnel.view', id=id))

@personnel.route('/<int:id>/deactivate', methods=['POST'])
@login_required
def deactivate(id):
    form = ActionForm()
    if form.validate_on_submit():
        try:
            person = Personnel.query.get_or_404(id)
            person.status = 'inactive'
            person.leave_date = datetime.utcnow().date()
            person.updated_at = datetime.utcnow()
            db.session.commit()
            flash('人员已停用！', 'warning')
        except Exception as e:
            db.session.rollback()
            flash(f'操作失败：{str(e)}', 'danger')
    return redirect(url_for('personnel.view', id=id))

@personnel.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    form = ActionForm()
    if form.validate_on_submit():
        try:
            person = Personnel.query.get_or_404(id)
            db.session.delete(person)
            db.session.commit()
            flash('人员已删除！', 'success')
            return redirect(url_for('personnel.list'))
        except Exception as e:
            db.session.rollback()
            flash(f'删除失败：{str(e)}', 'danger')
    return redirect(url_for('personnel.view', id=id))
