from flask_wtf import FlaskForm
from wtforms import HiddenField, SubmitField
from wtforms.validators import DataRequired

class ActionForm(FlaskForm):
    submit = SubmitField('确认')
