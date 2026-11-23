"""
EstUnidadesUsuarios, formularios
"""

from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField
from wtforms.validators import DataRequired

from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.usuarios.models import Usuario


class EstUnidadUsuarioForm(FlaskForm):
    """Formulario EstUnidadUsuario"""

    est_unidad = SelectField("Unidad de Estadística", coerce=int, validators=[DataRequired()])
    usuario = SelectField("Usuario Asignado", coerce=int, validators=[DataRequired()])
    guardar = SubmitField("Guardar")

    def __init__(self, *args, **kwargs):
        """Inicializar y cargar opciones"""
        super().__init__(*args, **kwargs)
        self.est_unidad.choices = [
            (u.id, f"{u.clave} - {u.descripcion}")
            for u in EstUnidad.query.filter_by(estatus="A").order_by(EstUnidad.clave).all()
        ]
        self.usuario.choices = [
            (usr.id, f"{usr.username} - {usr.nombre}")
            for usr in Usuario.query.filter_by(estatus="A").order_by(Usuario.username).all()
        ]
