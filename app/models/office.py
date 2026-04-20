from app.extensions import db


class Office(db.Model):
    __tablename__ = 'offices'

    officeCode = db.Column(db.String(10), primary_key=True)
    city = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(50), nullable=False)
    addressLine1 = db.Column(db.String(50), nullable=False)
    addressLine2 = db.Column(db.String(50))
    state = db.Column(db.String(50))
    country = db.Column(db.String(50), nullable=False)
    postalCode = db.Column(db.String(15), nullable=False)
    territory = db.Column(db.String(10), nullable=False)

    # Relationships
    employees = db.relationship('Employee', backref='office', lazy='dynamic')

    def __repr__(self):
        return f'<Office {self.officeCode} - {self.city}>'
