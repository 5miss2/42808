from flask_wtf import FlaskForm
from wtforms import SelectField, DateField, DateTimeField, DecimalField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Optional, NumberRange
from datetime import date, datetime

class AttendanceForm(FlaskForm):
    personnel_id = SelectField('人员', coerce=int, validators=[DataRequired()])
    work_order_id = SelectField('关联派单', coerce=int, validators=[Optional()])
    attendance_date = DateField('考勤日期', format='%Y-%m-%d', 
                                default=date.today, validators=[DataRequired()])
    check_in_time = DateTimeField('签到时间', format='%Y-%m-%d %H:%M',
                                   validators=[Optional()])
    check_out_time = DateTimeField('签退时间', format='%Y-%m-%d %H:%M',
                                    validators=[Optional()])
    work_hours = DecimalField('工作时长(小时)', validators=[
        Optional(), NumberRange(min=0)
    ], default=0.0)
    overtime_hours = DecimalField('加班时长(小时)', validators=[
        Optional(), NumberRange(min=0)
    ], default=0.0)
    remarks = TextAreaField('备注', validators=[Optional()])
    
    submit = SubmitField('保存')
