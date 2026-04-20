from app.extensions import ma
from app.models.customer import Customer


class CustomerSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Customer
        include_fk = True
        load_instance = True

    salesRepName = ma.Method('get_sales_rep_name')

    def get_sales_rep_name(self, obj):
        if obj.salesRep:
            return f'{obj.salesRep.firstName} {obj.salesRep.lastName}'
        return None


class CustomerListSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Customer
        fields = (
            'customerNumber', 'customerName', 'contactLastName',
            'contactFirstName', 'phone', 'city', 'country', 'creditLimit'
        )
