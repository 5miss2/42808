from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired, Length, Email, Optional
from datetime import date

class PersonnelForm(FlaskForm):
    personnel_code = StringField('人员编号', validators=[
        DataRequired(), Length(max=50)
    ])
    provider_id = SelectField('所属服务商', coerce=int, validators=[DataRequired()])
    name = StringField('姓名', validators=[
        DataRequired(), Length(max=100)
    ])
    id_card = StringField('身份证号', validators=[
        Optional(), Length(max=18)
    ])
    gender = SelectField('性别', choices=[
        ('', '请选择'),
        ('male', '男'),
        ('female', '女')
    ], validators=[Optional()])
    birth_date = DateField('出生日期', format='%Y-%m-%d', validators=[Optional()])
    phone = StringField('联系电话', validators=[
        DataRequired(), Length(max=20)
    ])
    email = StringField('邮箱', validators=[
        Optional(), Email(), Length(max=120)
    ])
    address = StringField('住址', validators=[
        Optional(), Length(max=500)
    ])
    position = StringField('职位', validators=[
        Optional(), Length(max=100)
    ])
    skill_level = SelectField('技能等级', choices=[
        ('', '请选择'),
        ('senior', '高级'),
        ('intermediate', '中级'),
        ('junior', '初级')
    ], validators=[Optional()])
    certifications = TextAreaField('资质证书', validators=[Optional()])
    join_date = DateField('入职日期', format='%Y-%m-%d', 
                         default=date.today, validators=[Optional()])
    
    submit = SubmitField('保存')
