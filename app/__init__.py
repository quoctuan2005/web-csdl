from flask import Flask
from app.extensions import db, ma
from flask_cors import CORS
from app.config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    ma.init_app(app)
    CORS(app)

    # Register blueprints
    from app.api.customers import customers_bp
    from app.api.orders import orders_bp
    from app.api.products import products_bp
    from app.api.stats import stats_bp
    from app.api.reports import reports_bp
    from app.api.pivot import pivot_bp
    from app.api.chatbot import chatbot_bp
    from app.api.views import views_bp

    app.register_blueprint(customers_bp, url_prefix='/api/customers')
    app.register_blueprint(orders_bp, url_prefix='/api/orders')
    app.register_blueprint(products_bp, url_prefix='/api/products')
    app.register_blueprint(stats_bp, url_prefix='/api/stats')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    app.register_blueprint(pivot_bp, url_prefix='/api/pivot')
    app.register_blueprint(chatbot_bp, url_prefix='/api/chatbot')
    app.register_blueprint(views_bp)

    return app
