from flask import request
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt

from app.extensions import db
from app.models.productos import Producto


def _require_admin(claims: dict) -> bool:
    return claims.get("rol") == "admin"


class ProductoListResource(Resource):
    @jwt_required()
    def get(self):
        """Lista todos los productos activos. Soporta filtro por categoría."""
        categoria = request.args.get("categoria")
        query = Producto.query.filter_by(activo=True)
        if categoria:
            query = query.filter_by(categoria=categoria)
        productos = query.order_by(Producto.nombre).all()
        return {"productos": [p.to_dict() for p in productos]}, 200

    @jwt_required()
    def post(self):
        """Crea un nuevo producto. Solo admins."""
        claims = get_jwt()
        if not _require_admin(claims):
            return {"message": "Acceso denegado: se requiere rol admin"}, 403

        data = request.get_json(silent=True)
        if not data:
            return {"message": "No se enviaron datos"}, 400

        nombre = data.get("nombre", "").strip()
        if not nombre:
            return {"message": "El campo 'nombre' es requerido"}, 400

        try:
            precio = float(data.get("precio", 0))
            stock = int(data.get("stock", 0))
        except (ValueError, TypeError):
            return {"message": "precio y stock deben ser numéricos"}, 400

        if precio < 0:
            return {"message": "El campo 'precio' debe ser un número >= 0"}, 400
        if stock < 0:
            return {"message": "El stock no puede ser negativo"}, 400

        producto = Producto(          # ✅ sin cast redundante
            nombre=nombre,
            precio=precio,
            stock=stock,
            categoria=data.get("categoria"),
        )
        db.session.add(producto)
        db.session.commit()
        db.session.refresh(producto)

        return {
            "message": "Producto creado exitosamente",
            "producto": producto.to_dict(),
        }, 201


class ProductoDetailResource(Resource):
    @jwt_required()
    def get(self, producto_id: int):
        """Obtiene un producto por ID. Admins ven inactivos también."""
        claims = get_jwt()
        if _require_admin(claims):
            producto = Producto.query.get_or_404(producto_id)
        else:
            producto = Producto.query.filter_by(
                id=producto_id, activo=True
            ).first_or_404(description="Producto no encontrado o inactivo")
        return {"producto": producto.to_dict()}, 200

    @jwt_required()
    def put(self, producto_id: int):
        """Actualiza un producto. Solo admins."""
        claims = get_jwt()
        if not _require_admin(claims):
            return {"message": "Acceso denegado: se requiere rol admin"}, 403

        producto = Producto.query.get_or_404(producto_id)
        data = request.get_json(silent=True)
        if not data:
            return {"message": "No se enviaron datos"}, 400

        if "nombre" in data:                      # ✅ validación explícita
            nombre = data["nombre"].strip()
            if not nombre:
                return {"message": "El campo 'nombre' no puede estar vacío"}, 400
            producto.nombre = nombre

        if "precio" in data:
            try:
                precio = float(data["precio"])
            except (ValueError, TypeError):
                return {"message": "precio debe ser numérico"}, 400
            if precio < 0:
                return {"message": "El precio no puede ser negativo"}, 400
            producto.precio = precio

        if "stock" in data:
            try:
                stock = int(data["stock"])
            except (ValueError, TypeError):
                return {"message": "stock debe ser un entero"}, 400
            if stock < 0:
                return {"message": "El stock no puede ser negativo"}, 400
            producto.stock = stock

        if "categoria" in data:
            producto.categoria = data["categoria"]

        db.session.commit()
        db.session.refresh(producto)

        return {"message": "Producto actualizado", "producto": producto.to_dict()}, 200

    @jwt_required()
    def delete(self, producto_id: int):
        """Soft-delete de un producto. Solo admins."""
        claims = get_jwt()
        if not _require_admin(claims):
            return {"message": "Acceso denegado: se requiere rol admin"}, 403

        producto = Producto.query.get_or_404(producto_id)
        producto.activo = False
        db.session.commit()
        return {"message": f"Producto '{producto.nombre}' desactivado"}, 200