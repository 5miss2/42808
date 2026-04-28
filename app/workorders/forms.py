from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateTimeField, SubmitField
from wtforms.validators import DataRequired, Length, Optional
from datetime import datetime

class WorkOrderForm(FlaskForm):
    order_code = StringField('派单编号', validators=[
        DataRequired(), Length(max=50)
    ])
    provider_id = SelectField('服务商', coerce=int, validators=[DataRequired()])
    contract_id = SelectField('关联合同', coerce=int, validators=[Optional()])
    personnel_id = SelectField('指派人员', coerce=int, validators=[Optional()])
    title = StringField('派单标题', validators=[
        DataRequired(), Length(max=200)
    ])
    description = TextAreaField('服务描述', validators=[Optional()])
    work_type = SelectField('服务类型', choices=[
        ('', '请选择'),
        ('installation', '安装'),
        ('maintenance', '维护'),
        ('repair', '维修'),
        ('inspection', '巡检'),
        ('training', '培训'),
        ('other', '其他')
    ], validators=[Optional()])
    location = StringField('服务地点', validators=[
        Optional(), Length(max=200)
    ])
    priority = SelectField('优先级', choices=[
        ('low', '低'),
        ('normal', '普通'),
        ('high', '高'),
        ('urgent', '紧急')
    ], default='normal', validators=[DataRequired()])
    plan_start_date = DateTimeField('计划开始时间', format='%Y-%m-%d %H:%M',
                                    default=datetime.now, validators=[DataRequired()])
    plan_end_date = DateTimeField('计划完成时间', format='%Y-%m-%d %H:%M',
                                  validators=[Optional()])
    
    submit = SubmitField('保存')
