from flask import Blueprint

settlements = Blueprint('settlements', __name__)

from . import views
