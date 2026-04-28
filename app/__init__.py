from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = '请先登录后再访问此页面。'
bcrypt = Bcrypt()

def create_app(config_name):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    from .main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from .auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from .providers import providers as providers_blueprint
    app.register_blueprint(providers_blueprint, url_prefix='/providers')
    
    from .contracts import contracts as contracts_blueprint
    app.register_blueprint(contracts_blueprint, url_prefix='/contracts')
    
    from .personnel import personnel as personnel_blueprint
    app.register_blueprint(personnel_blueprint, url_prefix='/personnel')
    
    from .workorders import workorders as workorders_blueprint
    app.register_blueprint(workorders_blueprint, url_prefix='/workorders')
    
    from .attendance import attendance as attendance_blueprint
    app.register_blueprint(attendance_blueprint, url_prefix='/attendance')
    
    from .quality import quality as quality_blueprint
    app.register_blueprint(quality_blueprint, url_prefix='/quality')
    
    from .settlements import settlements as settlements_blueprint
    app.register_blueprint(settlements_blueprint, url_prefix='/settlements')
    
    return app
