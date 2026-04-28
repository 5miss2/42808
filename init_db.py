from app import create_app, db
from app.models import User, Role

def init_database():
    app = create_app('default')
    
    with app.app_context():
        db.create_all()
        
        admin_role = Role.query.filter_by(name='admin').first()
        if not admin_role:
            admin_role = Role(name='admin', description='系统管理员')
            db.session.add(admin_role)
        
        user_role = Role.query.filter_by(name='user').first()
        if not user_role:
            user_role = Role(name='user', description='普通用户')
            db.session.add(user_role)
        
        manager_role = Role.query.filter_by(name='manager').first()
        if not manager_role:
            manager_role = Role(name='manager', description='管理人员')
            db.session.add(manager_role)
        
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@example.com',
                role=admin_role,
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
        
        db.session.commit()
        print('数据库初始化完成！')
        print(f'默认管理员账号: admin / admin123')

if __name__ == '__main__':
    init_database()
