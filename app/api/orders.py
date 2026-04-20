from flask import Blueprint, request, jsonify
from app.models.order import Order
from app.models.customer import Customer
from app.schemas.order_schema import OrderSchema, OrderListSchema
from app.extensions import db

orders_bp = Blueprint('orders', __name__)
order_schema = OrderSchema()
orders_list_schema = OrderListSchema(many=True)


@orders_bp.route('', methods=['GET'])
def get_orders():
    """Get all orders with pagination and filtering."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', '')
    customer_number = request.args.get('customer_number', type=int)

    query = Order.query

    if status:
        query = query.filter(Order.status == status)
    if customer_number:
        query = query.filter(Order.customerNumber == customer_number)

    query = query.order_by(Order.orderDate.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'data': orders_list_schema.dump(pagination.items),
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@orders_bp.route('/<int:order_number>', methods=['GET'])
def get_order(order_number):
    """Get a single order with its details."""
    order = Order.query.get_or_404(order_number)
    return jsonify(order_schema.dump(order))


@orders_bp.route('/search', methods=['GET'])
def search_orders():
    """Search orders by order number, customer name, status, or date range."""
    q = request.args.get('q', '')
    status = request.args.get('status', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    query = Order.query.join(Customer)

    if q:
        search = f'%{q}%'
        # Try to parse as order number
        try:
            order_num = int(q)
            query = query.filter(
                db.or_(
                    Order.orderNumber == order_num,
                    Customer.customerName.ilike(search)
                )
            )
        except ValueError:
            query = query.filter(Customer.customerName.ilike(search))

    if status:
        query = query.filter(Order.status == status)
    if date_from:
        query = query.filter(Order.orderDate >= date_from)
    if date_to:
        query = query.filter(Order.orderDate <= date_to)

    query = query.order_by(Order.orderDate.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'data': orders_list_schema.dump(pagination.items),
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@orders_bp.route('/statuses', methods=['GET'])
def get_statuses():
    """Get distinct list of order statuses."""
    statuses = db.session.query(Order.status).distinct().order_by(Order.status).all()
    return jsonify([s[0] for s in statuses])
