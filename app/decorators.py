from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('请先登录。', 'warning')
            return redirect(url_for('auth.login'))
        if current_user.role and current_user.role.name != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def manager_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('请先登录。', 'warning')
            return redirect(url_for('auth.login'))
        if current_user.role and current_user.role.name not in ['admin', 'manager']:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def permission_required(role_name):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('请先登录。', 'warning')
                return redirect(url_for('auth.login'))
            if not current_user.role or current_user.role.name != role_name:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator
