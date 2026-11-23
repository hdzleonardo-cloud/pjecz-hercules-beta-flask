"""
EstEntregasEnvios, formularios
"""

from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Optional

from pjecz_hercules_beta_flask.blueprints.est_entregas.models import EstEntrega
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.models import EstEntregaEnvio
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad


class EstEntregaEnvioForm(FlaskForm):
    """Formulario EstEntregaEnvio"""

    est_entrega = SelectField("Periodo / Entrega", coerce=int, validators=[DataRequired()])
    est_unidad = SelectField("Unidad de Estadística", coerce=int, validators=[DataRequired()])
    estado = SelectField("Estado", choices=EstEntregaEnvio.ESTADOS.items(), validators=[DataRequired()])
    comentarios_revision = TextAreaField("Comentarios de Revisión", validators=[Optional()])
    guardar = SubmitField("Guardar")

    def __init__(self, *args, **kwargs):
        """Inicializar y cargar opciones"""
        super().__init__(*args, **kwargs)
        self.est_entrega.choices = [
            (e.id, f"{e.clave} - {e.descripcion}")
            for e in EstEntrega.query.filter_by(estatus="A").order_by(EstEntrega.clave.desc()).all()
        ]
        self.est_unidad.choices = [
            (u.id, f"{u.clave} - {u.descripcion}")
            for u in EstUnidad.query.filter_by(estatus="A").order_by(EstUnidad.clave).all()
        ]


class EstEntregaEnvioRevisionForm(FlaskForm):
    """Formulario para revisión de un envío por STP"""

    estado = SelectField(
        "Resolución",
        choices=[("APROBADO", "Aprobar Envío"), ("RECHAZADO", "Rechazar Envío"), ("EN_REVISION", "Marcar En Revisión")],
        validators=[DataRequired()],
    )
    comentarios_revision = TextAreaField("Comentarios y Observaciones para la Entidad", validators=[Optional()])
    guardar = SubmitField("Guardar Dictamen")
