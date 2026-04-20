from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.order import Order
from app.models.orderdetail import OrderDetail
from app.models.customer import Customer
from app.models.product import Product
from app.models.payment import Payment
from app.models.employee import Employee
from sqlalchemy import func
import os

chatbot_bp = Blueprint('chatbot', __name__)


def query_database(intent, params=None):
    """Execute a database query based on detected intent."""
    params = params or {}

    if intent == 'total_revenue':
        result = db.session.query(
            func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach)
        ).scalar()
        return f"💰 Total revenue: ${float(result):,.2f}"

    elif intent == 'total_orders':
        result = db.session.query(func.count(Order.orderNumber)).scalar()
        return f"📦 Total orders: {result}"

    elif intent == 'total_customers':
        result = db.session.query(func.count(Customer.customerNumber)).scalar()
        return f"👥 Total customers: {result}"

    elif intent == 'top_products':
        limit = params.get('limit', 5)
        results = db.session.query(
            Product.productName,
            func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue')
        ).join(OrderDetail, Product.productCode == OrderDetail.productCode
        ).group_by(Product.productName
        ).order_by(func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
        ).limit(limit).all()

        lines = [f"🏆 Top {limit} Products by Revenue:"]
        for i, r in enumerate(results, 1):
            lines.append(f"  {i}. {r.productName} — ${float(r.revenue):,.2f}")
        return "\n".join(lines)

    elif intent == 'top_customers':
        limit = params.get('limit', 5)
        results = db.session.query(
            Customer.customerName,
            func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue')
        ).join(Order, Customer.customerNumber == Order.customerNumber
        ).join(OrderDetail, Order.orderNumber == OrderDetail.orderNumber
        ).group_by(Customer.customerName
        ).order_by(func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
        ).limit(limit).all()

        lines = [f"🌟 Top {limit} Customers by Revenue:"]
        for i, r in enumerate(results, 1):
            lines.append(f"  {i}. {r.customerName} — ${float(r.revenue):,.2f}")
        return "\n".join(lines)

    elif intent == 'order_status':
        results = db.session.query(
            Order.status,
            func.count(Order.orderNumber).label('cnt')
        ).group_by(Order.status).all()

        lines = ["📊 Order Status Breakdown:"]
        for r in results:
            lines.append(f"  • {r.status}: {r.cnt} orders")
        return "\n".join(lines)

    elif intent == 'revenue_by_country':
        results = db.session.query(
            Customer.country,
            func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue')
        ).join(Order, Customer.customerNumber == Order.customerNumber
        ).join(OrderDetail, Order.orderNumber == OrderDetail.orderNumber
        ).group_by(Customer.country
        ).order_by(func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).desc()
        ).limit(5).all()

        lines = ["🌍 Top 5 Countries by Revenue:"]
        for i, r in enumerate(results, 1):
            lines.append(f"  {i}. {r.country} — ${float(r.revenue):,.2f}")
        return "\n".join(lines)

    elif intent == 'revenue_by_month':
        year = params.get('year')
        query = db.session.query(
            func.year(Order.orderDate).label('yr'),
            func.month(Order.orderDate).label('mn'),
            func.sum(OrderDetail.quantityOrdered * OrderDetail.priceEach).label('revenue')
        ).join(OrderDetail, Order.orderNumber == OrderDetail.orderNumber)

        if year:
            query = query.filter(func.year(Order.orderDate) == year)

        results = query.group_by(
            func.year(Order.orderDate), func.month(Order.orderDate)
        ).order_by(
            func.year(Order.orderDate), func.month(Order.orderDate)
        ).all()

        month_names = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        title = f"📅 Monthly Revenue" + (f" ({year}):" if year else ":")
        lines = [title]
        for r in results:
            lines.append(f"  {month_names[r.mn]} {r.yr}: ${float(r.revenue):,.2f}")
        return "\n".join(lines)

    elif intent == 'search_customer':
        name = params.get('name', '')
        results = Customer.query.filter(
            Customer.customerName.ilike(f'%{name}%')
        ).limit(5).all()

        if not results:
            return f"🔍 No customers found matching '{name}'"

        lines = [f"🔍 Customers matching '{name}':"]
        for c in results:
            lines.append(f"  • {c.customerName} ({c.city}, {c.country})")
        return "\n".join(lines)

    elif intent == 'help':
        return """🤖 I can help you with:

  📊 **Statistics**: "total revenue", "total orders", "total customers"
  🏆 **Rankings**: "top products", "top customers"
  🌍 **Geography**: "revenue by country"
  📅 **Time**: "monthly revenue", "revenue in 2004"
  📦 **Orders**: "order status"
  🔍 **Search**: "find customer [name]"
  ❓ **Help**: "help", "what can you do?"

Just type your question naturally!"""

    return None


def detect_intent(message):
    """Rule-based intent detection from user message."""
    import re
    msg = message.lower().strip()

    # Help
    if any(w in msg for w in ['help', 'what can you', 'how to', 'hướng dẫn', 'giúp']):
        return 'help', {}

    # --- Top N patterns (check early, handles 'top 5 products', 'top 10 customers') ---
    top_match = re.search(r'top\s*(\d+)?\s*(product|sp|sản phẩm|sell)', msg)
    if top_match or any(w in msg for w in ['top product', 'best sell', 'sản phẩm bán chạy', 'sp bán chạy', 'best product']):
        num_match = re.search(r'(\d+)', msg)
        limit = int(num_match.group(1)) if num_match else 5
        return 'top_products', {'limit': limit}

    top_cust_match = re.search(r'top\s*(\d+)?\s*(customer|khách|kh)', msg)
    if top_cust_match or any(w in msg for w in ['top customer', 'khách hàng tốt', 'kh mua nhiều', 'best customer']):
        num_match = re.search(r'(\d+)', msg)
        limit = int(num_match.group(1)) if num_match else 5
        return 'top_customers', {'limit': limit}

    # Total revenue
    if any(w in msg for w in ['total revenue', 'tổng doanh thu', 'doanh thu', 'revenue']):
        year_match = re.search(r'(20\d{2})', msg)
        if year_match and any(w in msg for w in ['month', 'tháng', 'monthly']):
            return 'revenue_by_month', {'year': int(year_match.group(1))}
        if 'month' in msg or 'tháng' in msg:
            return 'revenue_by_month', {}
        if 'country' in msg or 'quốc gia' in msg or 'nước' in msg:
            return 'revenue_by_country', {}
        return 'total_revenue', {}

    # Monthly
    if 'month' in msg or 'tháng' in msg:
        year_match = re.search(r'(20\d{2})', msg)
        return 'revenue_by_month', {'year': int(year_match.group(1)) if year_match else None}

    # Total orders
    if any(w in msg for w in ['total order', 'tổng đơn', 'số đơn', 'how many order']):
        return 'total_orders', {}

    # Total customers
    if any(w in msg for w in ['total customer', 'tổng khách', 'số khách', 'how many customer']):
        return 'total_customers', {}

    # Order status
    if any(w in msg for w in ['order status', 'trạng thái đơn', 'status']):
        return 'order_status', {}

    # Revenue by country
    if any(w in msg for w in ['country', 'quốc gia', 'nước']):
        return 'revenue_by_country', {}

    # Search customer
    if any(w in msg for w in ['find customer', 'search customer', 'tìm khách', 'customer name', 'find']):
        for prefix in ['find customer ', 'search customer ', 'tìm khách ', 'customer name ', 'find ']:
            if prefix in msg:
                name = msg.split(prefix, 1)[1].strip()
                if name:
                    return 'search_customer', {'name': name}
        return 'help', {}

    return None, {}


@chatbot_bp.route('', methods=['POST'])
def chat():
    """Handle chatbot messages."""
    data = request.get_json()
    message = data.get('message', '').strip()

    if not message:
        return jsonify({'response': 'Please enter a message!'})

    # Detect intent
    intent, params = detect_intent(message)

    if intent:
        response = query_database(intent, params)
        if response:
            return jsonify({'response': response})

    # Fallback: try Gemini API if configured
    gemini_key = os.environ.get('GEMINI_API_KEY', '')
    if gemini_key and gemini_key != 'your_gemini_api_key_here':
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-2.0-flash')

            # Provide context about the database
            context = """You are a helpful assistant for a ClassicModels database analytics dashboard.
The database contains: customers, orders, orderdetails, products, productlines, employees, offices, payments.
Answer questions about the business data. Be concise and helpful.
If the user asks about specific data, suggest they use the dashboard features."""

            result = model.generate_content(f"{context}\n\nUser: {message}")
            return jsonify({'response': result.text})
        except Exception as e:
            pass

    # Default fallback
    return jsonify({
        'response': "🤔 I'm not sure I understand. Try asking about:\n"
                    "  • total revenue, total orders\n"
                    "  • top products, top customers\n"
                    "  • monthly revenue, revenue by country\n"
                    "  • order status\n"
                    "  • find customer [name]\n\n"
                    "Type 'help' for more options!"
    })
