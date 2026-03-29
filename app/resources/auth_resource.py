from flask import request
from flask_restful import Resource
from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models.usuario import Usuario


class RegisterResource(Resource):
    def post(self):
        data = request.get_json(silent=True)
        if not data:
            return {"message": "No se enviaron datos"}, 400

        username = data.get("username", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not all([username, email, password]):
            return {"message": "username, email y password son requeridos"}, 400

        if len(password) < 6:
            return {"message": "La contraseña debe tener al menos 6 caracteres"}, 400

        if Usuario.query.filter(
            (Usuario.username == username) | (Usuario.email == email)
        ).first():
            return {"message": "El usuario o email ya existe"}, 409

        usuario = Usuario(username=username, email=email, rol=data.get("rol", "vendedor"))
        usuario.set_password(password)
        db.session.add(usuario)
        db.session.commit()

        return {"message": "Usuario registrado exitosamente", "usuario": usuario.to_dict()}, 201


class LoginResource(Resource):
    def post(self):
        data = request.get_json(silent=True)
        if not data:
            return {"message": "No se enviaron datos"}, 400

        username = data.get("username", "").strip()
        password = data.get("password", "")

        if not all([username, password]):
            return {"message": "username y password son requeridos"}, 400

        usuario = Usuario.query.filter_by(username=username, activo=True).first()
        if not usuario or not usuario.check_password(password):
            return {"message": "Credenciales inválidas"}, 401

        token = create_access_token(
            identity=str(usuario.id),
            additional_claims={"rol": usuario.rol, "username": usuario.username},
        )

        return {
            "access_token": token,
            "usuario": usuario.to_dict(),
        }, 200
