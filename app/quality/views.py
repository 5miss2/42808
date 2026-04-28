from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.quality import quality
from app.models import QualityScore, Personnel, WorkOrder, db
from app.quality.forms import QualityScoreForm
from datetime import datetime, date

@quality.route('/')
@login_required
def list():
    scores = QualityScore.query.order_by(QualityScore.score_date.desc(),
                                          QualityScore.created_at.desc()).all()
    return render_template('quality/list.html', scores=scores)

@quality.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = QualityScoreForm()
    form.personnel_id.choices = [(p.id, p.name) for p in Personnel.query.filter_by(status='active').all()]
    form.work_order_id.choices = [(0, '无关联派单')] + \
        [(w.id, w.title) for w in WorkOrder.query.filter_by(status='completed').all()]
    
    if form.validate_on_submit():
        total_score = (
            (form.quality_score.data or 0) + 
            (form.efficiency_score.data or 0) + 
            (form.attitude_score.data or 0)
        ) / 3
        
        score = QualityScore(
            work_order_id=form.work_order_id.data if form.work_order_id.data != 0 else None,
            personnel_id=form.personnel_id.data,
            score_date=form.score_date.data,
            quality_score=form.quality_score.data,
            efficiency_score=form.efficiency_score.data,
            attitude_score=form.attitude_score.data,
            total_score=round(total_score, 2),
            comments=form.comments.data,
            rated_by=current_user.id,
            rated_at=datetime.utcnow(),
            status='draft'
        )
        db.session.add(score)
        db.session.commit()
        flash('质量评分创建成功！', 'success')
        return redirect(url_for('quality.list'))
    
    return render_template('quality/form.html', form=form, title='新增评分')

@quality.route('/<int:id>')
@login_required
def view(id):
    score = QualityScore.query.get_or_404(id)
    return render_template('quality/view.html', score=score)

@quality.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    score = QualityScore.query.get_or_404(id)
    form = QualityScoreForm(obj=score)
    form.personnel_id.choices = [(p.id, p.name) for p in Personnel.query.filter_by(status='active').all()]
    form.work_order_id.choices = [(0, '无关联派单')] + \
        [(w.id, w.title) for w in WorkOrder.query.filter(WorkOrder.status.in_(['completed'])).all()]
    
    if form.validate_on_submit():
        total_score = (
            (form.quality_score.data or 0) + 
            (form.efficiency_score.data or 0) + 
            (form.attitude_score.data or 0)
        ) / 3
        
        score.work_order_id = form.work_order_id.data if form.work_order_id.data != 0 else None
        form.populate_obj(score)
        score.total_score = round(total_score, 2)
        score.updated_at = datetime.utcnow()
        db.session.commit()
        flash('质量评分更新成功！', 'success')
        return redirect(url_for('quality.view', id=score.id))
    
    return render_template('quality/form.html', form=form, 
                          title='编辑评分', score=score)

@quality.route('/<int:id>/submit', methods=['POST'])
@login_required
def submit(id):
    score = QualityScore.query.get_or_404(id)
    score.status = 'submitted'
    score.updated_at = datetime.utcnow()
    db.session.commit()
    flash('评分已提交！', 'success')
    return redirect(url_for('quality.view', id=score.id))

@quality.route('/statistics')
@login_required
def statistics():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = QualityScore.query.filter(QualityScore.status.in_(['submitted', 'approved']))
    if start_date:
        query = query.filter(QualityScore.score_date >= start_date)
    if end_date:
        query = query.filter(QualityScore.score_date <= end_date)
    
    scores = query.all()
    
    stats = {}
    for score in scores:
        if score.personnel_id not in stats:
            stats[score.personnel_id] = {
                'personnel': score.personnel,
                'total_scores': 0,
                'total_quality': 0,
                'total_efficiency': 0,
                'total_attitude': 0,
                'count': 0
            }
        stats[score.personnel_id]['total_scores'] += score.total_score or 0
        stats[score.personnel_id]['total_quality'] += score.quality_score or 0
        stats[score.personnel_id]['total_efficiency'] += score.efficiency_score or 0
        stats[score.personnel_id]['total_attitude'] += score.attitude_score or 0
        stats[score.personnel_id]['count'] += 1
    
    for stat in stats.values():
        if stat['count'] > 0:
            stat['avg_score'] = round(stat['total_scores'] / stat['count'], 2)
            stat['avg_quality'] = round(stat['total_quality'] / stat['count'], 2)
            stat['avg_efficiency'] = round(stat['total_efficiency'] / stat['count'], 2)
            stat['avg_attitude'] = round(stat['total_attitude'] / stat['count'], 2)
    
    return render_template('quality/statistics.html',
                          stats=stats.values(),
                          start_date=start_date,
                          end_date=end_date)

@quality.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    score = QualityScore.query.get_or_404(id)
    db.session.delete(score)
    db.session.commit()
    flash('质量评分已删除！', 'success')
    return redirect(url_for('quality.list'))
