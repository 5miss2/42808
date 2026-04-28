from flask import Blueprint

workorders = Blueprint('workorders', __name__)

from . import views
