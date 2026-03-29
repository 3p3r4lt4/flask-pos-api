from app.extensions import db
from datetime import datetime
from zoneinfo import ZoneInfo

LIMA_TZ = ZoneInfo("America/Lima")

def now_lima():
    return datetime.now(LIMA_TZ).replace(tzinfo=None)

class Producto(db.Model):
    __tablename__ = "productos"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    categoria = db.Column(db.String(50), nullable=True)
    activo = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=now_lima)
    updated_at = db.Column(db.DateTime, default=now_lima, onupdate=now_lima)

    ventas = db.relationship("Venta", back_populates="producto", lazy=True)

    def __init__(self, nombre, precio, stock=0, categoria=None, activo=True):
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.categoria = categoria if categoria else "Sin categoría"
        self.activo = activo
        self.created_at = now_lima()
        self.updated_at = now_lima()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "precio": float(self.precio),
            "stock": self.stock,
            "categoria": self.categoria,
            "activo": self.activo,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }