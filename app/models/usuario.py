from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

from datetime import datetime
from zoneinfo import ZoneInfo

LIMA_TZ = ZoneInfo("America/Lima")

def now_lima() -> datetime:
    """Retorna la hora actual en zona horaria de Lima (UTC-5), sin tzinfo para PostgreSQL."""
    return datetime.now(LIMA_TZ).replace(tzinfo=None)



class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    rol = db.Column(db.String(20), default="vendedor")  # admin, vendedor
    activo = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=now_lima)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "rol": self.rol,
            "activo": self.activo,
        }
