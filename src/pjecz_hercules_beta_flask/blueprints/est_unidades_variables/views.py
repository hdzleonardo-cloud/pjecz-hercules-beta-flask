"""
EstUnidadesVariables, vistas
"""

import json

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from pjecz_hercules_beta_flask.blueprints.bitacoras.models import Bitacora
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.est_unidades_variables.forms import EstUnidadVariableForm
from pjecz_hercules_beta_flask.blueprints.est_unidades_variables.models import EstUnidadVariable
from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required
from pjecz_hercules_beta_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_hercules_beta_flask.lib.safe_string import safe_message

MODULO = "EST UNIDADES VARIABLES"

est_unidades_variables = Blueprint("est_unidades_variables", __name__, template_folder="templates")


@est_unidades_variables.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@est_unidades_variables.route("/est_unidades_variables/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Variables por Unidad"""
    draw, start, rows_per_page = get_datatable_parameters()
    consulta = EstUnidadVariable.query
    if "estatus" in request.form:
        consulta = consulta.filter(EstUnidadVariable.estatus == request.form["estatus"])
    else:
        consulta = consulta.filter(EstUnidadVariable.estatus == "A")
    if "est_unidad_id" in request.form:
        try:
            est_unidad_id = int(request.form["est_unidad_id"])
            consulta = consulta.filter(EstUnidadVariable.est_unidad_id == est_unidad_id)
        except ValueError:
            pass
    if "est_variable_id" in request.form:
        try:
            est_variable_id = int(request.form["est_variable_id"])
            consulta = consulta.filter(EstUnidadVariable.est_variable_id == est_variable_id)
        except ValueError:
            pass
    registros = consulta.order_by(EstUnidadVariable.orden, EstUnidadVariable.id).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "id": str(resultado.id),
                    "url": url_for("est_unidades_variables.detail", est_unidad_variable_id=resultado.id),
                },
                "unidad_clave": resultado.est_unidad.clave if resultado.est_unidad else "",
                "variable_clave": resultado.est_variable.clave if resultado.est_variable else "",
                "variable_descripcion": resultado.est_variable.descripcion if resultado.est_variable else "",
                "tipo_dato": resultado.est_variable.tipo_dato if resultado.est_variable else "",
                "obligatoria": resultado.obligatoria,
                "orden": resultado.orden,
            }
        )
    return output_datatable_json(draw, total, data)


@est_unidades_variables.route("/est_unidades_variables")
def list_active():
    """Listado de variables asignadas a unidades activas"""
    return render_template(
        "est_unidades_variables/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Variables por Unidad de Estadística",
        estatus="A",
    )


@est_unidades_variables.route("/est_unidades_variables/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de variables asignadas a unidades inactivas"""
    return render_template(
        "est_unidades_variables/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Variables por Unidad de Estadística Inactivas",
        estatus="B",
    )


@est_unidades_variables.route("/est_unidades_variables/<int:est_unidad_variable_id>")
def detail(est_unidad_variable_id):
    """Detalle de asignación de variable a unidad"""
    est_unidad_variable = EstUnidadVariable.query.get_or_404(est_unidad_variable_id)
    return render_template("est_unidades_variables/detail.jinja2", est_unidad_variable=est_unidad_variable)


@est_unidades_variables.route("/est_unidades_variables/nuevo", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.CREAR)
def new():
    """Nueva asignación de variable a unidad"""
    form = EstUnidadVariableForm()
    # Permitir prellenar est_unidad_id si viene por querystring
    if request.method == "GET" and "est_unidad_id" in request.args:
        try:
            form.est_unidad.data = int(request.args["est_unidad_id"])
        except ValueError:
            pass
    if form.validate_on_submit():
        es_valido = True
        unidad_id = form.est_unidad.data
        variable_id = form.est_variable.data
        existente = EstUnidadVariable.query.filter_by(est_unidad_id=unidad_id, est_variable_id=variable_id, estatus="A").first()
        if existente:
            flash("La variable ya está configurada para esta unidad.", "warning")
            es_valido = False
        if es_valido:
            est_unidad_variable = EstUnidadVariable(
                est_unidad_id=unidad_id,
                est_variable_id=variable_id,
                obligatoria=form.obligatoria.data,
                orden=form.orden.data,
            )
            est_unidad_variable.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Configurada variable {est_unidad_variable.est_variable.clave} en unidad {est_unidad_variable.est_unidad.clave}"),
                url=url_for("est_unidades_variables.detail", est_unidad_variable_id=est_unidad_variable.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    return render_template("est_unidades_variables/new.jinja2", form=form)


@est_unidades_variables.route("/est_unidades_variables/edicion/<int:est_unidad_variable_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def edit(est_unidad_variable_id):
    """Editar configuración de variable en unidad"""
    est_unidad_variable = EstUnidadVariable.query.get_or_404(est_unidad_variable_id)
    form = EstUnidadVariableForm()
    if form.validate_on_submit():
        es_valido = True
        unidad_id = form.est_unidad.data
        variable_id = form.est_variable.data
        if (est_unidad_variable.est_unidad_id != unidad_id or est_unidad_variable.est_variable_id != variable_id):
            existente = EstUnidadVariable.query.filter_by(est_unidad_id=unidad_id, est_variable_id=variable_id, estatus="A").first()
            if existente and existente.id != est_unidad_variable.id:
                es_valido = False
                flash("La variable ya está configurada para esta unidad.", "warning")
        if es_valido:
            est_unidad_variable.est_unidad_id = unidad_id
            est_unidad_variable.est_variable_id = variable_id
            est_unidad_variable.obligatoria = form.obligatoria.data
            est_unidad_variable.orden = form.orden.data
            est_unidad_variable.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Editada variable {est_unidad_variable.est_variable.clave} en unidad {est_unidad_variable.est_unidad.clave}"),
                url=url_for("est_unidades_variables.detail", est_unidad_variable_id=est_unidad_variable.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    form.est_unidad.data = est_unidad_variable.est_unidad_id
    form.est_variable.data = est_unidad_variable.est_variable_id
    form.obligatoria.data = est_unidad_variable.obligatoria
    form.orden.data = est_unidad_variable.orden
    return render_template("est_unidades_variables/edit.jinja2", form=form, est_unidad_variable=est_unidad_variable)


@est_unidades_variables.route("/est_unidades_variables/eliminar/<int:est_unidad_variable_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def delete(est_unidad_variable_id):
    """Eliminar configuración de variable"""
    est_unidad_variable = EstUnidadVariable.query.get_or_404(est_unidad_variable_id)
    if est_unidad_variable.estatus == "A":
        est_unidad_variable.delete()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Eliminada asignación {est_unidad_variable.id}"),
            url=url_for("est_unidades_variables.detail", est_unidad_variable_id=est_unidad_variable.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_unidades_variables.detail", est_unidad_variable_id=est_unidad_variable.id))


@est_unidades_variables.route("/est_unidades_variables/recuperar/<int:est_unidad_variable_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def recover(est_unidad_variable_id):
    """Recuperar configuración de variable"""
    est_unidad_variable = EstUnidadVariable.query.get_or_404(est_unidad_variable_id)
    if est_unidad_variable.estatus == "B":
        est_unidad_variable.recover()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Recuperada asignación {est_unidad_variable.id}"),
            url=url_for("est_unidades_variables.detail", est_unidad_variable_id=est_unidad_variable.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_unidades_variables.detail", est_unidad_variable_id=est_unidad_variable.id))
