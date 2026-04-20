from app.extensions import db


class Order(db.Model):
    __tablename__ = 'orders'

    orderNumber = db.Column(db.Integer, primary_key=True)
    orderDate = db.Column(db.Date, nullable=False)
    requiredDate = db.Column(db.Date, nullable=False)
    shippedDate = db.Column(db.Date)
    status = db.Column(db.String(15), nullable=False)
    comments = db.Column(db.Text)
    customerNumber = db.Column(db.Integer, db.ForeignKey('customers.customerNumber'), nullable=False)

    # Relationships
    orderDetails = db.relationship('OrderDetail', backref='order', lazy='dynamic')

    def __repr__(self):
        return f'<Order {self.orderNumber} - {self.status}>'

    @property
    def totalAmount(self):
        return sum(d.lineTotal for d in self.orderDetails.all())
