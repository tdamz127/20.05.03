from flask import Flask
from sqlalchemy import text, inspect
from models import db, SystemConfig

from routes_system import sys_bp
from routes_dashboard import dash_bp
from routes_ads import ads_bp
from routes_orders import orders_bp

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dispatcher.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()
    try:
        inspector = inspect(db.engine)
        if 'system_config' in inspector.get_table_names():
            existing_cols_sys = [col['name'] for col in inspector.get_columns('system_config')]
            with db.engine.connect() as conn:
                if 'proxy_ip' not in existing_cols_sys: conn.execute(text("ALTER TABLE system_config ADD COLUMN proxy_ip VARCHAR(50)"))
                if 'proxy_port' not in existing_cols_sys: conn.execute(text("ALTER TABLE system_config ADD COLUMN proxy_port VARCHAR(10)"))
                if 'proxy_user' not in existing_cols_sys: conn.execute(text("ALTER TABLE system_config ADD COLUMN proxy_user VARCHAR(50)"))
                if 'proxy_pass' not in existing_cols_sys: conn.execute(text("ALTER TABLE system_config ADD COLUMN proxy_pass VARCHAR(50)"))
                conn.commit()
                
        if 'ad_config' in inspector.get_table_names():
            existing_cols_ad = [col['name'] for col in inspector.get_columns('ad_config')]
            with db.engine.connect() as conn:
                if 'min_usdt' not in existing_cols_ad: conn.execute(text("ALTER TABLE ad_config ADD COLUMN min_usdt VARCHAR(50)"))
                if 'max_usdt' not in existing_cols_ad: conn.execute(text("ALTER TABLE ad_config ADD COLUMN max_usdt VARCHAR(50)"))
                if 'margin' not in existing_cols_ad: conn.execute(text("ALTER TABLE ad_config ADD COLUMN margin VARCHAR(50) DEFAULT '0'"))
                conn.commit()
    except Exception as e: pass

    if not SystemConfig.query.first():
        db.session.add(SystemConfig(core_group_name=""))
        db.session.commit()

app.register_blueprint(sys_bp)
app.register_blueprint(dash_bp)
app.register_blueprint(ads_bp)
app.register_blueprint(orders_bp)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5007, debug=True)