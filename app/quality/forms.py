from flask_wtf import FlaskForm
from wtforms import SelectField, DateField, DecimalField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Optional, NumberRange
from datetime import date

class QualityScoreForm(FlaskForm):
    personnel_id = SelectField('被评价人员', coerce=int, validators=[DataRequired()])
    work_order_id = SelectField('关联派单', coerce=int, validators=[Optional()])
    score_date = DateField('评价日期', format='%Y-%m-%d', 
                           default=date.today, validators=[DataRequired()])
    quality_score = DecimalField('服务质量评分(0-100)', validators=[
        DataRequired(), NumberRange(min=0, max=100)
    ], default=80.0)
    efficiency_score = DecimalField('工作效率评分(0-100)', validators=[
        DataRequired(), NumberRange(min=0, max=100)
    ], default=80.0)
    attitude_score = DecimalField('服务态度评分(0-100)', validators=[
        DataRequired(), NumberRange(min=0, max=100)
    ], default=80.0)
    comments = TextAreaField('评价意见', validators=[Optional()])
    
    submit = SubmitField('保存')
