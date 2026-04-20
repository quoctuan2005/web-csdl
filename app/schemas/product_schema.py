from app.extensions import ma
from app.models.product import Product


class ProductSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product
        include_fk = True
        load_instance = True


class ProductListSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Product
        fields = (
            'productCode', 'productName', 'productLine',
            'productScale', 'productVendor', 'quantityInStock',
            'buyPrice', 'MSRP'
        )
