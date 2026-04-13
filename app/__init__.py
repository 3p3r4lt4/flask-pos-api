from flask import Flask
from flask_restful import Api
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager

from app.extensions import db, jwt, migrate
from app.models.productos import Producto
from app.models.ventas import Venta
from app.models.usuario import Usuario

from app.resources.auth_resource import LoginResource, RegisterResource
from app.resources.productos_resource import ProductoListResource, ProductoDetailResource
from app.resources.ventas_resource import VentaListResource, VentaDetailResource


def create_app(config_name="default"):
    app = Flask(__name__)
    app.config.from_object(f"app.config.{config_name.capitalize()}Config")

    db.init_app(app)
    jwt.init_app(app)        
    migrate.init_app(app, db) 

    api = Api(app)

    # Auth (público)
    api.add_resource(RegisterResource, "/auth/register")
    api.add_resource(LoginResource, "/auth/login")

    # Productos CRUD (protegido con JWT)
    api.add_resource(ProductoListResource, "/productos")
    api.add_resource(ProductoDetailResource, "/productos/<int:producto_id>")

    # Ventas (lógica de negocio protegida)
    api.add_resource(VentaListResource, "/ventas")
    api.add_resource(VentaDetailResource, "/ventas/<int:venta_id>")

    return app
