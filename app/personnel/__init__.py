from flask import Blueprint

personnel = Blueprint('personnel', __name__)

from . import views
