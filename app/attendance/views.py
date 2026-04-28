from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.attendance import attendance
from app.models import Attendance, Personnel, WorkOrder, db
from app.attendance.forms import AttendanceForm
from datetime import datetime, date

@attendance.route('/')
@login_required
def list():
    attendance_list = Attendance.query.order_by(Attendance.attendance_date.desc(), 
                                                 Attendance.created_at.desc()).all()
    return render_template('attendance/list.html', attendances=attendance_list)

@attendance.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = AttendanceForm()
    form.personnel_id.choices = [(p.id, p.name) for p in Personnel.query.filter_by(status='active').all()]
    form.work_order_id.choices = [(0, '无关联派单')] + \
        [(w.id, w.title) for w in WorkOrder.query.filter(WorkOrder.status.in_(['pending', 'in_progress'])).all()]
    
    if form.validate_on_submit():
        attendance_record = Attendance(
            personnel_id=form.personnel_id.data,
            work_order_id=form.work_order_id.data if form.work_order_id.data != 0 else None,
            attendance_date=form.attendance_date.data,
            check_in_time=form.check_in_time.data,
            check_out_time=form.check_out_time.data,
            work_hours=form.work_hours.data,
            overtime_hours=form.overtime_hours.data,
            remarks=form.remarks.data,
            status='pending'
        )
        db.session.add(attendance_record)
        db.session.commit()
        flash('考勤记录创建成功！', 'success')
        return redirect(url_for('attendance.list'))
    
    return render_template('attendance/form.html', form=form, title='新增考勤')

@attendance.route('/<int:id>')
@login_required
def view(id):
    attendance_record = Attendance.query.get_or_404(id)
    return render_template('attendance/view.html', attendance=attendance_record)

@attendance.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    attendance_record = Attendance.query.get_or_404(id)
    form = AttendanceForm(obj=attendance_record)
    form.personnel_id.choices = [(p.id, p.name) for p in Personnel.query.filter_by(status='active').all()]
    form.work_order_id.choices = [(0, '无关联派单')] + \
        [(w.id, w.title) for w in WorkOrder.query.filter(WorkOrder.status.in_(['pending', 'in_progress', 'completed'])).all()]
    
    if form.validate_on_submit():
        attendance_record.work_order_id = form.work_order_id.data if form.work_order_id.data != 0 else None
        form.populate_obj(attendance_record)
        attendance_record.updated_at = datetime.utcnow()
        db.session.commit()
        flash('考勤记录更新成功！', 'success')
        return redirect(url_for('attendance.view', id=attendance_record.id))
    
    return render_template('attendance/form.html', form=form, 
                          title='编辑考勤', attendance=attendance_record)

@attendance.route('/<int:id>/approve', methods=['POST'])
@login_required
def approve(id):
    attendance_record = Attendance.query.get_or_404(id)
    attendance_record.status = 'approved'
    attendance_record.approved_by = current_user.id
    attendance_record.approved_at = datetime.utcnow()
    db.session.commit()
    flash('考勤已审核通过！', 'success')
    return redirect(url_for('attendance.view', id=attendance_record.id))

@attendance.route('/<int:id>/reject', methods=['POST'])
@login_required
def reject(id):
    attendance_record = Attendance.query.get_or_404(id)
    attendance_record.status = 'rejected'
    attendance_record.updated_at = datetime.utcnow()
    db.session.commit()
    flash('考勤审核未通过！', 'warning')
    return redirect(url_for('attendance.view', id=attendance_record.id))

@attendance.route('/statistics')
@login_required
def statistics():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Attendance.query
    if start_date:
        query = query.filter(Attendance.attendance_date >= start_date)
    if end_date:
        query = query.filter(Attendance.attendance_date <= end_date)
    
    attendance_list = query.all()
    
    stats = {}
    for record in attendance_list:
        if record.personnel_id not in stats:
            stats[record.personnel_id] = {
                'personnel': record.personnel,
                'total_days': 0,
                'total_hours': 0,
                'overtime_hours': 0
            }
        stats[record.personnel_id]['total_days'] += 1
        stats[record.personnel_id]['total_hours'] += record.work_hours or 0
        stats[record.personnel_id]['overtime_hours'] += record.overtime_hours or 0
    
    return render_template('attendance/statistics.html', 
                          stats=stats.values(),
                          start_date=start_date,
                          end_date=end_date)

@attendance.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    attendance_record = Attendance.query.get_or_404(id)
    db.session.delete(attendance_record)
    db.session.commit()
    flash('考勤记录已删除！', 'success')
    return redirect(url_for('attendance.list'))
