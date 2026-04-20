from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.order import Order
from app.models.orderdetail import OrderDetail
from app.models.customer import Customer
from app.models.product import Product
from sqlalchemy import func

pivot_bp = Blueprint('pivot', __name__)


@pivot_bp.route('/sales-data', methods=['GET'])
def pivot_sales_data():
    """Raw sales data for PivotTable.js — each row is one order detail line."""
    results = db.session.query(
        Order.orderNumber,
        Order.orderDate,
        Order.status,
        Customer.customerName,
        Customer.country,
        Customer.city,
        Product.productName,
        Product.productLine,
        Product.productVendor,
        Product.productScale,
        OrderDetail.quantityOrdered,
        OrderDetail.priceEach,
        (OrderDetail.quantityOrdered * OrderDetail.priceEach).label('lineTotal'),
        func.year(Order.orderDate).label('orderYear'),
        func.month(Order.orderDate).label('orderMonth'),
        func.quarter(Order.orderDate).label('orderQuarter')
    ).join(
        OrderDetail, Order.orderNumber == OrderDetail.orderNumber
    ).join(
        Customer, Order.customerNumber == Customer.customerNumber
    ).join(
        Product, OrderDetail.productCode == Product.productCode
    ).all()

    month_names = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    return jsonify([{
        'Order #': r.orderNumber,
        'Order Date': r.orderDate.isoformat() if r.orderDate else '',
        'Status': r.status,
        'Customer': r.customerName,
        'Country': r.country,
        'City': r.city,
        'Product': r.productName,
        'Product Line': r.productLine,
        'Vendor': r.productVendor,
        'Scale': r.productScale,
        'Quantity': int(r.quantityOrdered),
        'Price Each': float(r.priceEach),
        'Line Total': float(r.lineTotal),
        'Year': int(r.orderYear),
        'Month': month_names[int(r.orderMonth)],
        'Quarter': f'Q{r.orderQuarter}'
    } for r in results])
