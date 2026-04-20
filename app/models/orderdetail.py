from app.extensions import db


class OrderDetail(db.Model):
    __tablename__ = 'orderdetails'

    orderNumber = db.Column(db.Integer, db.ForeignKey('orders.orderNumber'), primary_key=True)
    productCode = db.Column(db.String(15), db.ForeignKey('products.productCode'), primary_key=True)
    quantityOrdered = db.Column(db.Integer, nullable=False)
    priceEach = db.Column(db.Numeric(10, 2), nullable=False)
    orderLineNumber = db.Column(db.SmallInteger, nullable=False)

    def __repr__(self):
        return f'<OrderDetail {self.orderNumber}-{self.productCode}>'

    @property
    def lineTotal(self):
        return float(self.quantityOrdered * self.priceEach)
