from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.main import main
from app.models import Provider, Contract, Personnel, WorkOrder, Attendance, QualityScore, Settlement, db
from datetime import datetime, timedelta

@main.route('/')
@main.route('/index')
@login_required
def index():
    stats = {
        'total_providers': Provider.query.count(),
        'active_providers': Provider.query.filter_by(status='approved').count(),
        'total_contracts': Contract.query.count(),
        'active_contracts': Contract.query.filter(
            Contract.status == 'active',
            Contract.end_date >= datetime.now().date()
        ).count(),
        'total_personnel': Personnel.query.count(),
        'active_personnel': Personnel.query.filter_by(status='active').count(),
        'total_work_orders': WorkOrder.query.count(),
        'pending_work_orders': WorkOrder.query.filter_by(status='pending').count(),
        'in_progress_work_orders': WorkOrder.query.filter_by(status='in_progress').count(),
        'pending_attendances': Attendance.query.filter_by(status='pending').count(),
        'pending_settlements': Settlement.query.filter_by(status='pending').count()
    }
    
    recent_work_orders = WorkOrder.query.order_by(
        WorkOrder.created_at.desc()
    ).limit(10).all()
    
    recent_quality_scores = QualityScore.query.order_by(
        QualityScore.created_at.desc()
    ).limit(5).all()
    
    return render_template('index.html', 
                         stats=stats,
                         recent_work_orders=recent_work_orders,
                         recent_quality_scores=recent_quality_scores,
                         now=datetime.now())

@main.route('/dashboard')
@login_required
def dashboard():
    return redirect(url_for('main.index'))
