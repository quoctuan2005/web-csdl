from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.order import Order
from app.models.orderdetail import OrderDetail
from app.models.customer import Customer
from app.models.product import Product
from app.models.payment import Payment
from app.models.employee import Employee
from sqlalchemy import func

stats_bp = Blueprint('stats', __name__)


@stats_bp.route('/overview', methods=['GET'])
def get_overview():
    """Get dashboard overview KPIs."""
    # Total revenue
    total_revenue = db.session.query(
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach)
    ).scalar() or 0

    # Total orders
    total_orders = db.session.query(func.count(Order.orderNumber)).scalar() or 0

    # Total customers
    total_customers = db.session.query(func.count(Customer.customerNumber)).scalar() or 0

    # Total products
    total_products = db.session.query(func.count(Product.productCode)).scalar() or 0

    # Avg order value
    avg_order_value = float(total_revenue) / total_orders if total_orders > 0 else 0

    # Total payments
    total_payments = db.session.query(func.sum(Payment.amount)).scalar() or 0

    return jsonify({
        'totalRevenue': float(total_revenue),
        'totalOrders': total_orders,
        'totalCustomers': total_customers,
        'totalProducts': total_products,
        'avgOrderValue': round(avg_order_value, 2),
        'totalPayments': float(total_payments)
    })


@stats_bp.route('/revenue-by-month', methods=['GET'])
def revenue_by_month():
    """Get monthly revenue trend."""
    year = request.args.get('year', type=int)

    query = db.session.query(
        func.year(Order.orderDate).label('year'),
        func.month(Order.orderDate).label('month'),
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue')
    ).join(OrderDetail, Order.orderNumber == OrderDetail.orderNumber)

    if year:
        query = query.filter(func.year(Order.orderDate) == year)

    results = query.group_by(
        func.year(Order.orderDate),
        func.month(Order.orderDate)
    ).order_by(
        func.year(Order.orderDate),
        func.month(Order.orderDate)
    ).all()

    return jsonify([{
        'year': r.year,
        'month': r.month,
        'revenue': float(r.revenue)
    } for r in results])


@stats_bp.route('/top-products', methods=['GET'])
def top_products():
    """Get top selling products."""
    limit = request.args.get('limit', 10, type=int)

    results = db.session.query(
        Product.productName,
        Product.productCode,
        Product.productLine,
        func.sum(OrderDetail.quantityOrdered).label('totalQuantity'),
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('totalRevenue')
    ).join(
        OrderDetail, Product.productCode == OrderDetail.productCode
    ).group_by(
        Product.productCode, Product.productName, Product.productLine
    ).order_by(
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
    ).limit(limit).all()

    return jsonify([{
        'productName': r.productName,
        'productCode': r.productCode,
        'productLine': r.productLine,
        'totalQuantity': int(r.totalQuantity),
        'totalRevenue': float(r.totalRevenue)
    } for r in results])


@stats_bp.route('/top-customers', methods=['GET'])
def top_customers():
    """Get top customers by revenue."""
    limit = request.args.get('limit', 10, type=int)

    results = db.session.query(
        Customer.customerNumber,
        Customer.customerName,
        Customer.country,
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('totalRevenue'),
        func.count(func.distinct(Order.orderNumber)).label('totalOrders')
    ).join(
        Order, Customer.customerNumber == Order.customerNumber
    ).join(
        OrderDetail, Order.orderNumber == OrderDetail.orderNumber
    ).group_by(
        Customer.customerNumber, Customer.customerName, Customer.country
    ).order_by(
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
    ).limit(limit).all()

    return jsonify([{
        'customerNumber': r.customerNumber,
        'customerName': r.customerName,
        'country': r.country,
        'totalRevenue': float(r.totalRevenue),
        'totalOrders': int(r.totalOrders)
    } for r in results])


@stats_bp.route('/order-status', methods=['GET'])
def order_status_stats():
    """Get order counts by status."""
    results = db.session.query(
        Order.status,
        func.count(Order.orderNumber).label('count')
    ).group_by(Order.status).order_by(func.count(Order.orderNumber).desc()).all()

    return jsonify([{
        'status': r.status,
        'count': r.count
    } for r in results])


@stats_bp.route('/revenue-by-productline', methods=['GET'])
def revenue_by_productline():
    """Get revenue breakdown by product line."""
    results = db.session.query(
        Product.productLine,
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue'),
        func.sum(OrderDetail.quantityOrdered).label('quantity')
    ).join(
        OrderDetail, Product.productCode == OrderDetail.productCode
    ).group_by(
        Product.productLine
    ).order_by(
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
    ).all()

    return jsonify([{
        'productLine': r.productLine,
        'revenue': float(r.revenue),
        'quantity': int(r.quantity)
    } for r in results])


@stats_bp.route('/revenue-by-country', methods=['GET'])
def revenue_by_country():
    """Get revenue by customer country."""
    limit = request.args.get('limit', 15, type=int)

    results = db.session.query(
        Customer.country,
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue'),
        func.count(func.distinct(Customer.customerNumber)).label('customerCount')
    ).join(
        Order, Customer.customerNumber == Order.customerNumber
    ).join(
        OrderDetail, Order.orderNumber == OrderDetail.orderNumber
    ).group_by(
        Customer.country
    ).order_by(
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
    ).limit(limit).all()

    return jsonify([{
        'country': r.country,
        'revenue': float(r.revenue),
        'customerCount': int(r.customerCount)
    } for r in results])


@stats_bp.route('/employee-performance', methods=['GET'])
def employee_performance():
    """Get sales performance by employee."""
    results = db.session.query(
        Employee.employeeNumber,
        Employee.firstName,
        Employee.lastName,
        func.count(func.distinct(Customer.customerNumber)).label('customerCount'),
        func.count(func.distinct(Order.orderNumber)).label('orderCount'),
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('totalRevenue')
    ).join(
        Customer, Employee.employeeNumber == Customer.salesRepEmployeeNumber
    ).join(
        Order, Customer.customerNumber == Order.customerNumber
    ).join(
        OrderDetail, Order.orderNumber == OrderDetail.orderNumber
    ).group_by(
        Employee.employeeNumber, Employee.firstName, Employee.lastName
    ).order_by(
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
    ).all()

    return jsonify([{
        'employeeNumber': r.employeeNumber,
        'name': f'{r.firstName} {r.lastName}',
        'customerCount': int(r.customerCount),
        'orderCount': int(r.orderCount),
        'totalRevenue': float(r.totalRevenue)
    } for r in results])


@stats_bp.route('/years', methods=['GET'])
def get_years():
    """Get distinct years from orders."""
    results = db.session.query(
        func.distinct(func.year(Order.orderDate)).label('year')
    ).order_by(func.year(Order.orderDate)).all()

    return jsonify([r.year for r in results])
