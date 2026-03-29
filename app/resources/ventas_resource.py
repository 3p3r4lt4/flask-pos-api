from flask import request
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from app.extensions import db
from app.models.ventas import Venta
from app.models.productos import Producto

# ── Lógica de Negocio ──────────────────────────────────────────────────────────
DESCUENTO_POR_VOLUMEN = {
    10: 0.05,   # 5 % si cantidad >= 10
    20: 0.10,   # 10 % si cantidad >= 20
    50: 0.15,   # 15 % si cantidad >= 50
}


def calcular_descuento(cantidad: int) -> float:
    """Aplica descuento por volumen de forma escalonada."""
    descuento = 0.0
    for umbral in sorted(DESCUENTO_POR_VOLUMEN.keys(), reverse=True):
        if cantidad >= umbral:
            descuento = DESCUENTO_POR_VOLUMEN[umbral]
            break
    return descuento


# ──────────────────────────────────────────────────────────────────────────────

class VentaListResource(Resource):
    @jwt_required()
    def get(self):
        """Lista ventas. Admins ven todas; vendedores solo las propias."""
        claims = get_jwt()
        usuario_id = int(get_jwt_identity())

        if claims.get("rol") == "admin":
            ventas = Venta.query.order_by(Venta.created_at.desc()).all()
        else:
            ventas = (
                Venta.query.filter_by(usuario_id=usuario_id)
                .order_by(Venta.created_at.desc())
                .all()
            )

        return {"ventas": [v.to_dict() for v in ventas]}, 200

    @jwt_required()
    def post(self):
        """
        Registra una venta con lógica de negocio:
        - Valida stock disponible
        - Captura precio histórico del producto (no afectable por cambios futuros)
        - Aplica descuento por volumen automáticamente
        - Descuenta stock del producto
        """
        data = request.get_json(silent=True)
        if not data:
            return {"message": "No se enviaron datos"}, 400

        producto_id = data.get("producto_id")
        cantidad = data.get("cantidad")

        if not producto_id or not cantidad:
            return {"message": "'producto_id' y 'cantidad' son requeridos"}, 400

        cantidad = int(cantidad)
        if cantidad <= 0:
            return {"message": "La cantidad debe ser mayor a 0"}, 400

        # Verificar que el producto existe y está activo
        producto = Producto.query.filter_by(id=producto_id, activo=True).first()
        if not producto:
            return {"message": "Producto no encontrado o inactivo"}, 404

        # Validar stock disponible
        if producto.stock < cantidad:
            return {
                "message": f"Stock insuficiente. Disponible: {producto.stock}, solicitado: {cantidad}"
            }, 422

        # Capturar precio en el momento de la venta (precio histórico)
        precio_unitario = float(producto.precio)
        subtotal = round(precio_unitario * cantidad, 2)

        # Calcular descuento por volumen (lógica de negocio)
        descuento_pct = calcular_descuento(cantidad)
        descuento_monto = round(subtotal * descuento_pct, 2)
        total = round(subtotal - descuento_monto, 2)

        usuario_id = int(get_jwt_identity())

        venta = Venta(
            producto_id=producto_id,
            usuario_id=usuario_id,
            cantidad=cantidad,
            precio_unitario=precio_unitario,
            subtotal=subtotal,
            descuento=descuento_monto,
            total=total,
        )

        # Descontar stock atómicamente
        producto.stock -= cantidad

        db.session.add(venta)
        db.session.commit()

        return {
            "message": "Venta registrada exitosamente",
            "descuento_aplicado": f"{int(descuento_pct * 100)}%",
            "venta": venta.to_dict(),
        }, 201


class VentaDetailResource(Resource):
    @jwt_required()
    def get(self, venta_id: int):
        """Obtiene detalle de una venta. Vendedores solo pueden ver las propias."""
        claims = get_jwt()
        usuario_id = int(get_jwt_identity())

        venta = Venta.query.get_or_404(venta_id)

        if claims.get("rol") != "admin" and venta.usuario_id != usuario_id:
            return {"message": "Acceso denegado"}, 403

        return {"venta": venta.to_dict()}, 200
