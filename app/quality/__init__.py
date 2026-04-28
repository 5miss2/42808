from flask import Blueprint

quality = Blueprint('quality', __name__)

from . import views
