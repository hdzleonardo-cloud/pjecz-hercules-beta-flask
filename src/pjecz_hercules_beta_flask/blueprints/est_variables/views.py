"""
EstVariables, vistas
"""

import json

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from pjecz_hercules_beta_flask.blueprints.bitacoras.models import Bitacora
from pjecz_hercules_beta_flask.blueprints.est_variables.forms import EstVariableForm
from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required
from pjecz_hercules_beta_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_hercules_beta_flask.lib.safe_string import safe_clave, safe_message, safe_string

MODULO = "EST VARIABLES"

est_variables = Blueprint("est_variables", __name__, template_folder="templates")


@est_variables.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@est_variables.route("/est_variables/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Variables de Estadística"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = EstVariable.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter(EstVariable.estatus == request.form["estatus"])
    else:
        consulta = consulta.filter(EstVariable.estatus == "A")
    if "clave" in request.form:
        try:
            clave = safe_clave(request.form["clave"])
            if clave != "":
                consulta = consulta.filter(EstVariable.clave.contains(clave))
        except ValueError:
            pass
    if "descripcion" in request.form:
        descripcion = safe_string(request.form["descripcion"], save_enie=True)
        if descripcion != "":
            consulta = consulta.filter(EstVariable.descripcion.contains(descripcion))
    if "tipo_dato" in request.form and request.form["tipo_dato"] != "":
        consulta = consulta.filter(EstVariable.tipo_dato == request.form["tipo_dato"])
    # Ordenar y paginar
    registros = consulta.order_by(EstVariable.clave).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "clave": resultado.clave,
                    "url": url_for("est_variables.detail", est_variable_id=resultado.id),
                },
                "descripcion": resultado.descripcion,
                "tipo_dato": resultado.tipo_dato,
                "unidad_medida": resultado.unidad_medida,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@est_variables.route("/est_variables")
def list_active():
    """Listado de Variables activas"""
    return render_template(
        "est_variables/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Variables de Estadística",
        estatus="A",
    )


@est_variables.route("/est_variables/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Variables inactivas"""
    return render_template(
        "est_variables/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Variables de Estadística Inactivas",
        estatus="B",
    )


@est_variables.route("/est_variables/<int:est_variable_id>")
def detail(est_variable_id):
    """Detalle de una Variable de Estadística"""
    est_variable = EstVariable.query.get_or_404(est_variable_id)
    return render_template("est_variables/detail.jinja2", est_variable=est_variable)


@est_variables.route("/est_variables/nuevo", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.CREAR)
def new():
    """Nueva Variable de Estadística"""
    form = EstVariableForm()
    if form.validate_on_submit():
        es_valido = True
        clave = safe_clave(form.clave.data)
        if EstVariable.query.filter_by(clave=clave).first():
            flash("La clave ya está en uso. Debe de ser única.", "warning")
            es_valido = False
        reglas = {}
        if form.reglas_validacion.data:
            try:
                reglas = json.loads(form.reglas_validacion.data)
            except json.JSONDecodeError:
                flash("El formato de las reglas de validación debe ser JSON válido.", "warning")
                es_valido = False
        if es_valido:
            est_variable = EstVariable(
                clave=clave,
                descripcion=safe_string(form.descripcion.data, save_enie=True),
                tipo_dato=form.tipo_dato.data,
                unidad_medida=safe_string(form.unidad_medida.data or "", save_enie=True),
                reglas_validacion=reglas,
            )
            est_variable.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Nueva Variable de Estadística {est_variable.clave}"),
                url=url_for("est_variables.detail", est_variable_id=est_variable.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    return render_template("est_variables/new.jinja2", form=form)


@est_variables.route("/est_variables/edicion/<int:est_variable_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def edit(est_variable_id):
    """Editar Variable de Estadística"""
    est_variable = EstVariable.query.get_or_404(est_variable_id)
    form = EstVariableForm()
    if form.validate_on_submit():
        es_valido = True
        clave = safe_clave(form.clave.data)
        if est_variable.clave != clave:
            existente = EstVariable.query.filter_by(clave=clave).first()
            if existente and existente.id != est_variable.id:
                es_valido = False
                flash("La clave ya está en uso. Debe de ser única.", "warning")
        reglas = {}
        if form.reglas_validacion.data:
            try:
                reglas = json.loads(form.reglas_validacion.data)
            except json.JSONDecodeError:
                flash("El formato de las reglas de validación debe ser JSON válido.", "warning")
                es_valido = False
        if es_valido:
            est_variable.clave = clave
            est_variable.descripcion = safe_string(form.descripcion.data, save_enie=True)
            est_variable.tipo_dato = form.tipo_dato.data
            est_variable.unidad_medida = safe_string(form.unidad_medida.data or "", save_enie=True)
            est_variable.reglas_validacion = reglas
            est_variable.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Editada Variable de Estadística {est_variable.clave}"),
                url=url_for("est_variables.detail", est_variable_id=est_variable.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    form.clave.data = est_variable.clave
    form.descripcion.data = est_variable.descripcion
    form.tipo_dato.data = est_variable.tipo_dato
    form.unidad_medida.data = est_variable.unidad_medida
    form.reglas_validacion.data = json.dumps(est_variable.reglas_validacion or {}, indent=2)
    return render_template("est_variables/edit.jinja2", form=form, est_variable=est_variable)


@est_variables.route("/est_variables/eliminar/<int:est_variable_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def delete(est_variable_id):
    """Eliminar Variable de Estadística"""
    est_variable = EstVariable.query.get_or_404(est_variable_id)
    if est_variable.estatus == "A":
        est_variable.delete()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Eliminada Variable de Estadística {est_variable.clave}"),
            url=url_for("est_variables.detail", est_variable_id=est_variable.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_variables.detail", est_variable_id=est_variable.id))


@est_variables.route("/est_variables/recuperar/<int:est_variable_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def recover(est_variable_id):
    """Recuperar Variable de Estadística"""
    est_variable = EstVariable.query.get_or_404(est_variable_id)
    if est_variable.estatus == "B":
        est_variable.recover()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Recuperada Variable de Estadística {est_variable.clave}"),
            url=url_for("est_variables.detail", est_variable_id=est_variable.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_variables.detail", est_variable_id=est_variable.id))
