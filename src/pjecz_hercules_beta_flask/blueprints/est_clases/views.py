"""
EstClases, vistas
"""

import json

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from pjecz_hercules_beta_flask.blueprints.bitacoras.models import Bitacora
from pjecz_hercules_beta_flask.blueprints.est_clases.forms import EstClaseForm
from pjecz_hercules_beta_flask.blueprints.est_clases.models import EstClase
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required
from pjecz_hercules_beta_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_hercules_beta_flask.lib.safe_string import safe_clave, safe_message, safe_string

MODULO = "EST CLASES"

est_clases = Blueprint("est_clases", __name__, template_folder="templates")


@est_clases.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@est_clases.route("/est_clases/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Clases de Estadística"""
    # Tomar parámetros de Datatables
    draw, start, rows_per_page = get_datatable_parameters()
    # Consultar
    consulta = EstClase.query
    # Primero filtrar por columnas propias
    if "estatus" in request.form:
        consulta = consulta.filter(EstClase.estatus == request.form["estatus"])
    else:
        consulta = consulta.filter(EstClase.estatus == "A")
    if "clave" in request.form:
        try:
            clave = safe_clave(request.form["clave"])
            if clave != "":
                consulta = consulta.filter(EstClase.clave.contains(clave))
        except ValueError:
            pass
    if "descripcion" in request.form:
        descripcion = safe_string(request.form["descripcion"], save_enie=True)
        if descripcion != "":
            consulta = consulta.filter(EstClase.descripcion.contains(descripcion))
    # Ordenar y paginar
    registros = consulta.order_by(EstClase.clave).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    # Elaborar datos para DataTable
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "clave": resultado.clave,
                    "url": url_for("est_clases.detail", est_clase_id=resultado.id),
                },
                "descripcion": resultado.descripcion,
            }
        )
    # Entregar JSON
    return output_datatable_json(draw, total, data)


@est_clases.route("/est_clases")
def list_active():
    """Listado de Clases activas"""
    return render_template(
        "est_clases/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Clases de Estadística",
        estatus="A",
    )


@est_clases.route("/est_clases/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de Clases inactivas"""
    return render_template(
        "est_clases/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Clases de Estadística Inactivas",
        estatus="B",
    )


@est_clases.route("/est_clases/<int:est_clase_id>")
def detail(est_clase_id):
    """Detalle de una Clase de Estadística"""
    est_clase = EstClase.query.get_or_404(est_clase_id)
    return render_template("est_clases/detail.jinja2", est_clase=est_clase)


@est_clases.route("/est_clases/nuevo", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.CREAR)
def new():
    """Nueva Clase de Estadística"""
    form = EstClaseForm()
    if form.validate_on_submit():
        es_valido = True
        clave = safe_clave(form.clave.data)
        if EstClase.query.filter_by(clave=clave).first():
            flash("La clave ya está en uso. Debe de ser única.", "warning")
            es_valido = False
        if es_valido:
            est_clase = EstClase(
                clave=clave,
                descripcion=safe_string(form.descripcion.data, save_enie=True),
            )
            est_clase.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Nueva Clase de Estadística {est_clase.clave}"),
                url=url_for("est_clases.detail", est_clase_id=est_clase.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    return render_template("est_clases/new.jinja2", form=form)


@est_clases.route("/est_clases/edicion/<int:est_clase_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def edit(est_clase_id):
    """Editar Clase de Estadística"""
    est_clase = EstClase.query.get_or_404(est_clase_id)
    form = EstClaseForm()
    if form.validate_on_submit():
        es_valido = True
        clave = safe_clave(form.clave.data)
        if est_clase.clave != clave:
            existente = EstClase.query.filter_by(clave=clave).first()
            if existente and existente.id != est_clase.id:
                es_valido = False
                flash("La clave ya está en uso. Debe de ser única.", "warning")
        if es_valido:
            est_clase.clave = clave
            est_clase.descripcion = safe_string(form.descripcion.data, save_enie=True)
            est_clase.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(f"Editada Clase de Estadística {est_clase.clave}"),
                url=url_for("est_clases.detail", est_clase_id=est_clase.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    form.clave.data = est_clase.clave
    form.descripcion.data = est_clase.descripcion
    return render_template("est_clases/edit.jinja2", form=form, est_clase=est_clase)


@est_clases.route("/est_clases/eliminar/<int:est_clase_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def delete(est_clase_id):
    """Eliminar Clase de Estadística"""
    est_clase = EstClase.query.get_or_404(est_clase_id)
    if est_clase.estatus == "A":
        est_clase.delete()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Eliminada Clase de Estadística {est_clase.clave}"),
            url=url_for("est_clases.detail", est_clase_id=est_clase.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_clases.detail", est_clase_id=est_clase.id))


@est_clases.route("/est_clases/recuperar/<int:est_clase_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def recover(est_clase_id):
    """Recuperar Clase de Estadística"""
    est_clase = EstClase.query.get_or_404(est_clase_id)
    if est_clase.estatus == "B":
        est_clase.recover()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Recuperada Clase de Estadística {est_clase.clave}"),
            url=url_for("est_clases.detail", est_clase_id=est_clase.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_clases.detail", est_clase_id=est_clase.id))
