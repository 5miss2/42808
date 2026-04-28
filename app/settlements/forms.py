from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DateField, DecimalField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Optional, NumberRange
from datetime import date

class SettlementForm(FlaskForm):
    settlement_code = StringField('结算单号', validators=[
        DataRequired(), Length(max=50)
    ])
    provider_id = SelectField('服务商', coerce=int, validators=[DataRequired()])
    contract_id = SelectField('关联合同', coerce=int, validators=[Optional()])
    work_order_id = SelectField('关联派单', coerce=int, validators=[Optional()])
    period_start = DateField('结算周期开始', format='%Y-%m-%d', 
                             validators=[DataRequired()])
    period_end = DateField('结算周期结束', format='%Y-%m-%d', 
                           validators=[DataRequired()])
    total_amount = DecimalField('结算总金额', validators=[
        DataRequired(), NumberRange(min=0)
    ], default=0.0)
    deduction_amount = DecimalField('扣款金额', validators=[
        Optional(), NumberRange(min=0)
    ], default=0.0)
    settlement_details = TextAreaField('结算明细', validators=[Optional()])
    remarks = TextAreaField('备注', validators=[Optional()])
    
    submit = SubmitField('保存')
