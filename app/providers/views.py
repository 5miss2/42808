from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.providers import providers
from app.models import Provider, db
from app.providers.forms import ProviderForm
from datetime import datetime

@providers.route('/')
@login_required
def list():
    providers_list = Provider.query.order_by(Provider.created_at.desc()).all()
    return render_template('providers/list.html', providers=providers_list)

@providers.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = ProviderForm()
    if form.validate_on_submit():
        provider = Provider(
            provider_code=form.provider_code.data,
            name=form.name.data,
            legal_person=form.legal_person.data,
            contact_person=form.contact_person.data,
            contact_phone=form.contact_phone.data,
            contact_email=form.contact_email.data,
            address=form.address.data,
            business_license=form.business_license.data,
            business_scope=form.business_scope.data,
            qualification_level=form.qualification_level.data,
            status='pending'
        )
        db.session.add(provider)
        db.session.commit()
        flash('服务商创建成功！', 'success')
        return redirect(url_for('providers.list'))
    
    return render_template('providers/form.html', form=form, title='新增服务商')

@providers.route('/<int:id>')
@login_required
def view(id):
    provider = Provider.query.get_or_404(id)
    return render_template('providers/view.html', provider=provider)

@providers.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    provider = Provider.query.get_or_404(id)
    form = ProviderForm(obj=provider)
    
    if form.validate_on_submit():
        form.populate_obj(provider)
        provider.updated_at = datetime.utcnow()
        db.session.commit()
        flash('服务商信息更新成功！', 'success')
        return redirect(url_for('providers.view', id=provider.id))
    
    return render_template('providers/form.html', form=form, 
                          title='编辑服务商', provider=provider)

@providers.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve(id):
    provider = Provider.query.get_or_404(id)
    provider.status = 'approved'
    provider.approved_by = current_user.id
    provider.approved_at = datetime.utcnow()
    db.session.commit()
    flash('服务商已审核通过！', 'success')
    return redirect(url_for('providers.view', id=provider.id))

@providers.route('/<int:id>/reject', methods=['POST'])
@login_required
def reject(id):
    provider = Provider.query.get_or_404(id)
    provider.status = 'rejected'
    provider.updated_at = datetime.utcnow()
    db.session.commit()
    flash('服务商审核未通过！', 'warning')
    return redirect(url_for('providers.view', id=provider.id))

@providers.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    provider = Provider.query.get_or_404(id)
    db.session.delete(provider)
    db.session.commit()
    flash('服务商已删除！', 'success')
    return redirect(url_for('providers.list'))
