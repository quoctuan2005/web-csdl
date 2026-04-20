from flask import Blueprint, render_template

views_bp = Blueprint('views', __name__)


@views_bp.route('/')
def dashboard():
    return render_template('index.html')


@views_bp.route('/customers')
def customers_page():
    return render_template('customers.html')


@views_bp.route('/orders')
def orders_page():
    return render_template('orders.html')


@views_bp.route('/products')
def products_page():
    return render_template('products.html')


@views_bp.route('/stats')
def stats_page():
    return render_template('stats.html')


@views_bp.route('/reports')
def reports_page():
    return render_template('reports.html')


@views_bp.route('/pivot')
def pivot_page():
    return render_template('pivot.html')


@views_bp.route('/search')
def search_page():
    return render_template('search.html')
