from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Email, Optional, ValidationError
from app.models import Provider

class ProviderForm(FlaskForm):
    provider_code = StringField('服务商编码', validators=[
        DataRequired(), Length(max=50)
    ])
    name = StringField('服务商名称', validators=[
        DataRequired(), Length(max=200)
    ])
    legal_person = StringField('法人代表', validators=[
        Optional(), Length(max=100)
    ])
    contact_person = StringField('联系人', validators=[
        DataRequired(), Length(max=100)
    ])
    contact_phone = StringField('联系电话', validators=[
        DataRequired(), Length(max=20)
    ])
    contact_email = StringField('联系邮箱', validators=[
        Optional(), Email(), Length(max=120)
    ])
    address = StringField('地址', validators=[
        Optional(), Length(max=500)
    ])
    business_license = StringField('营业执照号', validators=[
        Optional(), Length(max=100)
    ])
    business_scope = TextAreaField('经营范围', validators=[
        Optional()
    ])
    qualification_level = SelectField('资质等级', choices=[
        ('', '请选择'),
        ('A', 'A级'),
        ('B', 'B级'),
        ('C', 'C级'),
        ('D', 'D级')
    ], validators=[Optional()])
    
    submit = SubmitField('保存')
    
    def __init__(self, *args, **kwargs):
        self._provider = kwargs.pop('provider', None)
        super(ProviderForm, self).__init__(*args, **kwargs)
    
    def validate_provider_code(self, field):
        existing = Provider.query.filter_by(provider_code=field.data).first()
        if existing:
            if self._provider is None or existing.id != self._provider.id:
                raise ValidationError('该服务商编码已存在。')
