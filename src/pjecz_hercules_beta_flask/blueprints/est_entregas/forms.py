"""
EstEntregas, formularios
"""

from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length

from pjecz_hercules_beta_flask.blueprints.est_entregas.models import EstEntrega


class EstEntregaForm(FlaskForm):
    """Formulario EstEntrega"""

    clave = StringField("Clave (ej. 202611)", validators=[DataRequired(), Length(max=64)])
    descripcion = StringField("Descripción (ej. Estadística Mensual Noviembre 2026)", validators=[DataRequired(), Length(max=256)])
    fecha_inicio = DateField("Fecha de Inicio", validators=[DataRequired()])
    fecha_termino = DateField("Fecha de Término", validators=[DataRequired()])
    estado = SelectField("Estado", choices=EstEntrega.ESTADOS.items(), validators=[DataRequired()])
    guardar = SubmitField("Guardar")
