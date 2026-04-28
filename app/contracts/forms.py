from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, DecimalField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from datetime import date

class ContractForm(FlaskForm):
    contract_code = StringField('合同编号', validators=[
        DataRequired(), Length(max=50)
    ])
    provider_id = SelectField('服务商', coerce=int, validators=[DataRequired()])
    title = StringField('合同标题', validators=[
        DataRequired(), Length(max=200)
    ])
    contract_type = SelectField('合同类型', choices=[
        ('', '请选择'),
        ('service', '服务合同'),
        ('maintenance', '维护合同'),
        ('outsourcing', '外包合同'),
        ('other', '其他')
    ], validators=[Optional()])
    content = TextAreaField('合同内容', validators=[Optional()])
    start_date = DateField('开始日期', format='%Y-%m-%d', 
                           default=date.today, validators=[DataRequired()])
    end_date = DateField('结束日期', format='%Y-%m-%d', validators=[DataRequired()])
    amount = DecimalField('合同金额', validators=[
        Optional(), NumberRange(min=0)
    ], default=0.0)
    payment_terms = TextAreaField('付款条款', validators=[Optional()])
    
    submit = SubmitField('保存')
