"""
EstVariables, formularios
"""

from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable


class EstVariableForm(FlaskForm):
    """Formulario EstVariable"""

    clave = StringField("Clave", validators=[DataRequired(), Length(max=64)])
    descripcion = StringField("Descripción", validators=[DataRequired(), Length(max=256)])
    tipo_dato = SelectField("Tipo de Dato", choices=EstVariable.TIPOS_DATOS.items(), validators=[DataRequired()])
    unidad_medida = StringField("Unidad de Medida (ej. Expedientes)", validators=[Optional(), Length(max=64)])
    reglas_validacion = TextAreaField("Reglas de Validación (JSON)", validators=[Optional()], default="{}")
    guardar = SubmitField("Guardar")
