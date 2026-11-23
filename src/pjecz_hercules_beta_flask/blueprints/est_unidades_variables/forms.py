"""
EstUnidadesVariables, formularios
"""

from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, Optional

from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable


class EstUnidadVariableForm(FlaskForm):
    """Formulario EstUnidadVariable"""

    est_unidad = SelectField("Unidad de Estadística", coerce=int, validators=[DataRequired()])
    est_variable = SelectField("Variable de Estadística", coerce=int, validators=[DataRequired()])
    obligatoria = BooleanField("Obligatoria", default=True, validators=[Optional()])
    orden = IntegerField("Orden", default=1, validators=[DataRequired()])
    guardar = SubmitField("Guardar")

    def __init__(self, *args, **kwargs):
        """Inicializar y cargar opciones"""
        super().__init__(*args, **kwargs)
        self.est_unidad.choices = [
            (u.id, f"{u.clave} - {u.descripcion}")
            for u in EstUnidad.query.filter_by(estatus="A").order_by(EstUnidad.clave).all()
        ]
        self.est_variable.choices = [
            (v.id, f"{v.clave} - {v.descripcion} ({v.tipo_dato})")
            for v in EstVariable.query.filter_by(estatus="A").order_by(EstVariable.clave).all()
        ]
