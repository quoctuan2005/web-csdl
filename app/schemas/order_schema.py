from app.extensions import ma
from app.models.order import Order
from app.models.orderdetail import OrderDetail


class OrderDetailSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = OrderDetail
        include_fk = True
        load_instance = True

    productName = ma.Method('get_product_name')
    lineTotal = ma.Method('get_line_total')

    def get_product_name(self, obj):
        if obj.product:
            return obj.product.productName
        return None

    def get_line_total(self, obj):
        return float(obj.quantityOrdered * obj.priceEach)


class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order
        include_fk = True
        load_instance = True

    customerName = ma.Method('get_customer_name')
    orderDetails = ma.Method('get_order_details')

    def get_customer_name(self, obj):
        if obj.customer:
            return obj.customer.customerName
        return None

    def get_order_details(self, obj):
        details = obj.orderDetails.all()
        return OrderDetailSchema(many=True).dump(details)


class OrderListSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order
        fields = (
            'orderNumber', 'orderDate', 'requiredDate',
            'shippedDate', 'status', 'customerNumber'
        )

    customerName = ma.Method('get_customer_name')

    def get_customer_name(self, obj):
        if obj.customer:
            return obj.customer.customerName
        return None
