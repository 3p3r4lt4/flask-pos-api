from app.extensions import db

from datetime import datetime
from zoneinfo import ZoneInfo

LIMA_TZ = ZoneInfo("America/Lima")

def now_lima() -> datetime:
    """Retorna la hora actual en zona horaria de Lima (UTC-5), sin tzinfo para PostgreSQL."""
    return datetime.now(LIMA_TZ).replace(tzinfo=None)


class Venta(db.Model):
    __tablename__ = "ventas"

    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(
        db.Integer, db.ForeignKey("productos.id"), nullable=False
    )
    usuario_id = db.Column(
        db.Integer, db.ForeignKey("usuarios.id"), nullable=False
    )
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    descuento = db.Column(db.Numeric(5, 2), default=0.0)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=now_lima)

    producto = db.relationship("Producto", back_populates="ventas")
    usuario = db.relationship("Usuario", backref=db.backref("ventas", lazy=True))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "producto_id": self.producto_id,
            "producto": self.producto.nombre if self.producto else None,
            "usuario_id": self.usuario_id,
            "cantidad": self.cantidad,
            "precio_unitario": float(self.precio_unitario),
            "subtotal": float(self.subtotal),
            "descuento": float(self.descuento),
            "total": float(self.total),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
