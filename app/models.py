from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    description = db.Column(db.String(200))
    users = db.relationship('User', backref='role', lazy='dynamic')

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True)
    email = db.Column(db.String(120), unique=True, index=True)
    password_hash = db.Column(db.String(128))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Provider(db.Model):
    __tablename__ = 'providers'
    id = db.Column(db.Integer, primary_key=True)
    provider_code = db.Column(db.String(50), unique=True, index=True)
    name = db.Column(db.String(200), nullable=False)
    legal_person = db.Column(db.String(100))
    contact_person = db.Column(db.String(100))
    contact_phone = db.Column(db.String(20))
    contact_email = db.Column(db.String(120))
    address = db.Column(db.String(500))
    business_license = db.Column(db.String(100))
    business_scope = db.Column(db.Text)
    qualification_level = db.Column(db.String(50))
    status = db.Column(db.String(20), default='pending')
    rating = db.Column(db.Float, default=0.0)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    contracts = db.relationship('Contract', backref='provider', lazy='dynamic')
    personnel = db.relationship('Personnel', backref='provider', lazy='dynamic')
    work_orders = db.relationship('WorkOrder', backref='provider', lazy='dynamic')
    
    def __repr__(self):
        return f'<Provider {self.name}>'

class Contract(db.Model):
    __tablename__ = 'contracts'
    id = db.Column(db.Integer, primary_key=True)
    contract_code = db.Column(db.String(50), unique=True, index=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('providers.id'))
    title = db.Column(db.String(200), nullable=False)
    contract_type = db.Column(db.String(50))
    content = db.Column(db.Text)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    amount = db.Column(db.Float, default=0.0)
    payment_terms = db.Column(db.Text)
    status = db.Column(db.String(20), default='draft')
    sign_date = db.Column(db.Date)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    work_orders = db.relationship('WorkOrder', backref='contract', lazy='dynamic')
    settlements = db.relationship('Settlement', backref='contract', lazy='dynamic')
    
    def __repr__(self):
        return f'<Contract {self.title}>'

class Personnel(db.Model):
    __tablename__ = 'personnel'
    id = db.Column(db.Integer, primary_key=True)
    personnel_code = db.Column(db.String(50), unique=True, index=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('providers.id'))
    name = db.Column(db.String(100), nullable=False)
    id_card = db.Column(db.String(18))
    gender = db.Column(db.String(10))
    birth_date = db.Column(db.Date)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.String(500))
    position = db.Column(db.String(100))
    skill_level = db.Column(db.String(50))
    certifications = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')
    join_date = db.Column(db.Date)
    leave_date = db.Column(db.Date)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    work_orders = db.relationship('WorkOrder', backref='personnel', lazy='dynamic')
    attendances = db.relationship('Attendance', backref='personnel', lazy='dynamic')
    quality_scores = db.relationship('QualityScore', backref='personnel', lazy='dynamic')
    
    def __repr__(self):
        return f'<Personnel {self.name}>'

class WorkOrder(db.Model):
    __tablename__ = 'work_orders'
    id = db.Column(db.Integer, primary_key=True)
    order_code = db.Column(db.String(50), unique=True, index=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('providers.id'))
    contract_id = db.Column(db.Integer, db.ForeignKey('contracts.id'))
    personnel_id = db.Column(db.Integer, db.ForeignKey('personnel.id'))
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    work_type = db.Column(db.String(50))
    location = db.Column(db.String(200))
    priority = db.Column(db.String(20), default='normal')
    status = db.Column(db.String(20), default='pending')
    plan_start_date = db.Column(db.DateTime)
    plan_end_date = db.Column(db.DateTime)
    actual_start_date = db.Column(db.DateTime)
    actual_end_date = db.Column(db.DateTime)
    assigned_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    assigned_at = db.Column(db.DateTime)
    completed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    completed_at = db.Column(db.DateTime)
    result_description = db.Column(db.Text)
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    attendances = db.relationship('Attendance', backref='work_order', lazy='dynamic')
    quality_scores = db.relationship('QualityScore', backref='work_order', lazy='dynamic')
    settlements = db.relationship('Settlement', backref='work_order', lazy='dynamic')
    
    def __repr__(self):
        return f'<WorkOrder {self.title}>'

class Attendance(db.Model):
    __tablename__ = 'attendances'
    id = db.Column(db.Integer, primary_key=True)
    personnel_id = db.Column(db.Integer, db.ForeignKey('personnel.id'))
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'))
    attendance_date = db.Column(db.Date, nullable=False)
    check_in_time = db.Column(db.DateTime)
    check_out_time = db.Column(db.DateTime)
    work_hours = db.Column(db.Float, default=0.0)
    overtime_hours = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='pending')
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Attendance {self.attendance_date}>'

class QualityScore(db.Model):
    __tablename__ = 'quality_scores'
    id = db.Column(db.Integer, primary_key=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'))
    personnel_id = db.Column(db.Integer, db.ForeignKey('personnel.id'))
    score_date = db.Column(db.Date, nullable=False)
    total_score = db.Column(db.Float, default=0.0)
    quality_score = db.Column(db.Float, default=0.0)
    efficiency_score = db.Column(db.Float, default=0.0)
    attitude_score = db.Column(db.Float, default=0.0)
    comments = db.Column(db.Text)
    rated_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    rated_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='draft')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<QualityScore {self.total_score}>'

class Settlement(db.Model):
    __tablename__ = 'settlements'
    id = db.Column(db.Integer, primary_key=True)
    settlement_code = db.Column(db.String(50), unique=True, index=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('providers.id'))
    contract_id = db.Column(db.Integer, db.ForeignKey('contracts.id'))
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'))
    period_start = db.Column(db.Date)
    period_end = db.Column(db.Date)
    total_amount = db.Column(db.Float, default=0.0)
    deduction_amount = db.Column(db.Float, default=0.0)
    actual_amount = db.Column(db.Float, default=0.0)
    settlement_details = db.Column(db.Text)
    status = db.Column(db.String(20), default='draft')
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    payment_date = db.Column(db.Date)
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Settlement {self.settlement_code}>'
