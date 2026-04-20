from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.order import Order
from app.models.orderdetail import OrderDetail
from app.models.customer import Customer
from app.models.product import Product
from app.models.payment import Payment
from sqlalchemy import func

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/monthly-sales', methods=['GET'])
def monthly_sales():
    """Detailed monthly sales report."""
    year = request.args.get('year', type=int)

    query = db.session.query(
        func.year(Order.orderDate).label('year'),
        func.month(Order.orderDate).label('month'),
        func.count(func.distinct(Order.orderNumber)).label('orderCount'),
        func.count(func.distinct(Order.customerNumber)).label('customerCount'),
        func.sum(OrderDetail.quantityOrdered).label('totalQuantity'),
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

    month_names = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    return jsonify([{
        'year': r.year,
        'month': r.month,
        'monthName': month_names[r.month],
        'orderCount': int(r.orderCount),
        'customerCount': int(r.customerCount),
        'totalQuantity': int(r.totalQuantity),
        'revenue': float(r.revenue)
    } for r in results])


@reports_bp.route('/by-country', methods=['GET'])
def sales_by_country():
    """Sales report grouped by country."""
    results = db.session.query(
        Customer.country,
        func.count(func.distinct(Customer.customerNumber)).label('customerCount'),
        func.count(func.distinct(Order.orderNumber)).label('orderCount'),
        func.sum(OrderDetail.quantityOrdered).label('totalQuantity'),
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue')
    ).join(
        Order, Customer.customerNumber == Order.customerNumber
    ).join(
        OrderDetail, Order.orderNumber == OrderDetail.orderNumber
    ).group_by(Customer.country).order_by(
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
    ).all()

    return jsonify([{
        'country': r.country,
        'customerCount': int(r.customerCount),
        'orderCount': int(r.orderCount),
        'totalQuantity': int(r.totalQuantity),
        'revenue': float(r.revenue)
    } for r in results])


@reports_bp.route('/by-productline', methods=['GET'])
def sales_by_productline():
    """Sales report grouped by product line."""
    results = db.session.query(
        Product.productLine,
        func.count(func.distinct(Product.productCode)).label('productCount'),
        func.count(func.distinct(Order.orderNumber)).label('orderCount'),
        func.sum(OrderDetail.quantityOrdered).label('totalQuantity'),
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue'),
        func.avg(OrderDetail.priceEach).label('avgPrice')
    ).join(
        OrderDetail, Product.productCode == OrderDetail.productCode
    ).join(
        Order, OrderDetail.orderNumber == Order.orderNumber
    ).group_by(Product.productLine).order_by(
        func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
    ).all()

    return jsonify([{
        'productLine': r.productLine,
        'productCount': int(r.productCount),
        'orderCount': int(r.orderCount),
        'totalQuantity': int(r.totalQuantity),
        'revenue': float(r.revenue),
        'avgPrice': round(float(r.avgPrice), 2)
    } for r in results])


@reports_bp.route('/customer-credit', methods=['GET'])
def customer_credit_report():
    """Customer credit analysis — credit limit vs total payments."""
    results = db.session.query(
        Customer.customerNumber,
        Customer.customerName,
        Customer.country,
        Customer.creditLimit,
        func.coalesce(func.sum(Payment.amount), 0).label('totalPaid')
    ).outerjoin(
        Payment, Customer.customerNumber == Payment.customerNumber
    ).group_by(
        Customer.customerNumber, Customer.customerName,
        Customer.country, Customer.creditLimit
    ).order_by(Customer.customerName).all()

    return jsonify([{
        'customerNumber': r.customerNumber,
        'customerName': r.customerName,
        'country': r.country,
        'creditLimit': float(r.creditLimit) if r.creditLimit else 0,
        'totalPaid': float(r.totalPaid),
        'utilization': round(float(r.totalPaid) / float(r.creditLimit) * 100, 1) if r.creditLimit and float(r.creditLimit) > 0 else 0
    } for r in results])
