from flask import Blueprint, request, jsonify
from app.models.product import Product
from app.models.productline import ProductLine
from app.schemas.product_schema import ProductSchema, ProductListSchema
from app.extensions import db

products_bp = Blueprint('products', __name__)
product_schema = ProductSchema()
products_list_schema = ProductListSchema(many=True)


@products_bp.route('', methods=['GET'])
def get_products():
    """Get all products with pagination and filtering."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    product_line = request.args.get('product_line', '')
    vendor = request.args.get('vendor', '')

    query = Product.query

    if product_line:
        query = query.filter(Product.productLine == product_line)
    if vendor:
        query = query.filter(Product.productVendor.ilike(f'%{vendor}%'))

    query = query.order_by(Product.productName)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'data': products_list_schema.dump(pagination.items),
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@products_bp.route('/<string:product_code>', methods=['GET'])
def get_product(product_code):
    """Get a single product by code."""
    product = Product.query.get_or_404(product_code)
    return jsonify(product_schema.dump(product))


@products_bp.route('/search', methods=['GET'])
def search_products():
    """Search products by name, vendor, or product line."""
    q = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    if not q:
        return jsonify({'data': [], 'total': 0, 'pages': 0, 'current_page': 1})

    search = f'%{q}%'
    query = Product.query.filter(
        db.or_(
            Product.productName.ilike(search),
            Product.productVendor.ilike(search),
            Product.productLine.ilike(search),
            Product.productCode.ilike(search)
        )
    ).order_by(Product.productName)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'data': products_list_schema.dump(pagination.items),
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@products_bp.route('/lines', methods=['GET'])
def get_product_lines():
    """Get all product lines."""
    lines = ProductLine.query.order_by(ProductLine.productLine).all()
    return jsonify([{
        'productLine': l.productLine,
        'textDescription': l.textDescription
    } for l in lines])
