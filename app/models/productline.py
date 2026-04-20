from app.extensions import db


class ProductLine(db.Model):
    __tablename__ = 'productlines'

    productLine = db.Column(db.String(50), primary_key=True)
    textDescription = db.Column(db.String(4000))
    htmlDescription = db.Column(db.Text)
    image = db.Column(db.LargeBinary)

    # Relationships
    products = db.relationship('Product', backref='productLineRef', lazy='dynamic')

    def __repr__(self):
        return f'<ProductLine {self.productLine}>'
