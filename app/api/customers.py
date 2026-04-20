from flask import Blueprint, request, jsonify
from app.models.customer import Customer
from app.schemas.customer_schema import CustomerSchema, CustomerListSchema
from app.extensions import db

customers_bp = Blueprint('customers', __name__)
customer_schema = CustomerSchema()
customers_list_schema = CustomerListSchema(many=True)


@customers_bp.route('', methods=['GET'])
def get_customers():
    """Get all customers with pagination and optional filtering."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    country = request.args.get('country', '')
    city = request.args.get('city', '')

    query = Customer.query

    if country:
        query = query.filter(Customer.country.ilike(f'%{country}%'))
    if city:
        query = query.filter(Customer.city.ilike(f'%{city}%'))

    query = query.order_by(Customer.customerName)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'data': customers_list_schema.dump(pagination.items),
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@customers_bp.route('/<int:customer_number>', methods=['GET'])
def get_customer(customer_number):
    """Get a single customer by number."""
    customer = Customer.query.get_or_404(customer_number)
    return jsonify(customer_schema.dump(customer))


@customers_bp.route('/search', methods=['GET'])
def search_customers():
    """Search customers by name, city, country, or contact."""
    q = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    if not q:
        return jsonify({'data': [], 'total': 0, 'pages': 0, 'current_page': 1})

    search = f'%{q}%'
    query = Customer.query.filter(
        db.or_(
            Customer.customerName.ilike(search),
            Customer.contactLastName.ilike(search),
            Customer.contactFirstName.ilike(search),
            Customer.city.ilike(search),
            Customer.country.ilike(search),
            Customer.phone.ilike(search)
        )
    ).order_by(Customer.customerName)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'data': customers_list_schema.dump(pagination.items),
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@customers_bp.route('/countries', methods=['GET'])
def get_countries():
    """Get distinct list of countries."""
    countries = db.session.query(Customer.country).distinct().order_by(Customer.country).all()
    return jsonify([c[0] for c in countries])
