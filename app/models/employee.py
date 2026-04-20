from app.extensions import db


class Employee(db.Model):
    __tablename__ = 'employees'

    employeeNumber = db.Column(db.Integer, primary_key=True)
    lastName = db.Column(db.String(50), nullable=False)
    firstName = db.Column(db.String(50), nullable=False)
    extension = db.Column(db.String(10), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    officeCode = db.Column(db.String(10), db.ForeignKey('offices.officeCode'), nullable=False)
    reportsTo = db.Column(db.Integer, db.ForeignKey('employees.employeeNumber'))
    jobTitle = db.Column(db.String(50), nullable=False)

    # Relationships
    manager = db.relationship('Employee', remote_side=[employeeNumber], backref='subordinates')
    customers = db.relationship('Customer', backref='salesRep', lazy='dynamic')

    def __repr__(self):
        return f'<Employee {self.employeeNumber} - {self.firstName} {self.lastName}>'

    @property
    def fullName(self):
        return f'{self.firstName} {self.lastName}'
