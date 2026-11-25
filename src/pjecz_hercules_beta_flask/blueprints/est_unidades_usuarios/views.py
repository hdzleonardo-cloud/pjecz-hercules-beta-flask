"""
EstUnidadesUsuarios, vistas
"""

import json

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from pjecz_hercules_beta_flask.blueprints.bitacoras.models import Bitacora
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.est_unidades_usuarios.forms import EstUnidadUsuarioForm
from pjecz_hercules_beta_flask.blueprints.est_unidades_usuarios.models import EstUnidadUsuario
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required
from pjecz_hercules_beta_flask.blueprints.usuarios.models import Usuario
from pjecz_hercules_beta_flask.lib.datatables import get_datatable_parameters, output_datatable_json
from pjecz_hercules_beta_flask.lib.safe_string import safe_message

MODULO = "EST UNIDADES USUARIOS"

est_unidades_usuarios = Blueprint("est_unidades_usuarios", __name__, template_folder="templates")


@est_unidades_usuarios.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@est_unidades_usuarios.route("/est_unidades_usuarios/datatable_json", methods=["GET", "POST"])
def datatable_json():
    """DataTable JSON para listado de Usuarios por Unidad de Estadística"""
    draw, start, rows_per_page = get_datatable_parameters()
    consulta = EstUnidadUsuario.query
    if "estatus" in request.form:
        consulta = consulta.filter(EstUnidadUsuario.estatus == request.form["estatus"])
    else:
        consulta = consulta.filter(EstUnidadUsuario.estatus == "A")
    if "est_unidad_id" in request.form:
        try:
            est_unidad_id = int(request.form["est_unidad_id"])
            consulta = consulta.filter(EstUnidadUsuario.est_unidad_id == est_unidad_id)
        except ValueError:
            pass
    if "usuario_id" in request.form:
        try:
            usuario_id = int(request.form["usuario_id"])
            consulta = consulta.filter(EstUnidadUsuario.usuario_id == usuario_id)
        except ValueError:
            pass
    registros = consulta.order_by(EstUnidadUsuario.id.desc()).offset(start).limit(rows_per_page).all()
    total = consulta.count()
    data = []
    for resultado in registros:
        data.append(
            {
                "detalle": {
                    "id": str(resultado.id),
                    "url": url_for("est_unidades_usuarios.detail", est_unidad_usuario_id=resultado.id),
                },
                "unidad_clave": resultado.est_unidad.clave if resultado.est_unidad else "",
                "usuario_email": resultado.usuario.email if resultado.usuario else "",
                "usuario_nombre": resultado.usuario.nombre if resultado.usuario else "",
            }
        )
    return output_datatable_json(draw, total, data)


@est_unidades_usuarios.route("/est_unidades_usuarios")
def list_active():
    """Listado de asignaciones activas"""
    return render_template(
        "est_unidades_usuarios/list.jinja2",
        filtros=json.dumps({"estatus": "A"}),
        titulo="Usuarios de Unidades de Estadística",
        estatus="A",
    )


@est_unidades_usuarios.route("/est_unidades_usuarios/inactivos")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def list_inactive():
    """Listado de asignaciones inactivas"""
    return render_template(
        "est_unidades_usuarios/list.jinja2",
        filtros=json.dumps({"estatus": "B"}),
        titulo="Usuarios de Unidades de Estadística Inactivos",
        estatus="B",
    )


@est_unidades_usuarios.route("/est_unidades_usuarios/<int:est_unidad_usuario_id>")
def detail(est_unidad_usuario_id):
    """Detalle de asignación de usuario a unidad"""
    est_unidad_usuario = EstUnidadUsuario.query.get_or_404(est_unidad_usuario_id)
    return render_template("est_unidades_usuarios/detail.jinja2", est_unidad_usuario=est_unidad_usuario)


@est_unidades_usuarios.route("/est_unidades_usuarios/nuevo", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.CREAR)
def new():
    """Nueva asignación de usuario a unidad"""
    form = EstUnidadUsuarioForm()
    # Permitir prellenar est_unidad_id si viene por querystring
    if request.method == "GET" and "est_unidad_id" in request.args:
        try:
            form.est_unidad.data = int(request.args["est_unidad_id"])
        except ValueError:
            pass
    if form.validate_on_submit():
        es_valido = True
        unidad_id = form.est_unidad.data
        usr_id = form.usuario.data
        existente = EstUnidadUsuario.query.filter_by(est_unidad_id=unidad_id, usuario_id=usr_id, estatus="A").first()
        if existente:
            flash("El usuario ya está asignado a esta unidad.", "warning")
            es_valido = False
        if es_valido:
            est_unidad_usuario = EstUnidadUsuario(
                est_unidad_id=unidad_id,
                usuario_id=usr_id,
            )
            est_unidad_usuario.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(
                    f"Asignado usuario {est_unidad_usuario.usuario.email} a unidad {est_unidad_usuario.est_unidad.clave}"
                ),
                url=url_for("est_unidades_usuarios.detail", est_unidad_usuario_id=est_unidad_usuario.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    return render_template("est_unidades_usuarios/new.jinja2", form=form)


@est_unidades_usuarios.route("/est_unidades_usuarios/edicion/<int:est_unidad_usuario_id>", methods=["GET", "POST"])
@permission_required(MODULO, Permiso.MODIFICAR)
def edit(est_unidad_usuario_id):
    """Editar asignación de usuario a unidad"""
    est_unidad_usuario = EstUnidadUsuario.query.get_or_404(est_unidad_usuario_id)
    form = EstUnidadUsuarioForm()
    if form.validate_on_submit():
        es_valido = True
        unidad_id = form.est_unidad.data
        usr_id = form.usuario.data
        if (est_unidad_usuario.est_unidad_id != unidad_id or est_unidad_usuario.usuario_id != usr_id):
            existente = EstUnidadUsuario.query.filter_by(est_unidad_id=unidad_id, usuario_id=usr_id, estatus="A").first()
            if existente and existente.id != est_unidad_usuario.id:
                es_valido = False
                flash("El usuario ya está asignado a esta unidad.", "warning")
        if es_valido:
            est_unidad_usuario.est_unidad_id = unidad_id
            est_unidad_usuario.usuario_id = usr_id
            est_unidad_usuario.save()
            bitacora = Bitacora(
                modulo=Modulo.query.filter_by(nombre=MODULO).first(),
                usuario=current_user,
                descripcion=safe_message(
                    f"Editada asignación usuario {est_unidad_usuario.usuario.email} - unidad {est_unidad_usuario.est_unidad.clave}"
                ),
                url=url_for("est_unidades_usuarios.detail", est_unidad_usuario_id=est_unidad_usuario.id),
            )
            bitacora.save()
            flash(bitacora.descripcion, "success")
            return redirect(bitacora.url)
    form.est_unidad.data = est_unidad_usuario.est_unidad_id
    form.usuario.data = est_unidad_usuario.usuario_id
    return render_template("est_unidades_usuarios/edit.jinja2", form=form, est_unidad_usuario=est_unidad_usuario)


@est_unidades_usuarios.route("/est_unidades_usuarios/eliminar/<int:est_unidad_usuario_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def delete(est_unidad_usuario_id):
    """Eliminar asignación"""
    est_unidad_usuario = EstUnidadUsuario.query.get_or_404(est_unidad_usuario_id)
    if est_unidad_usuario.estatus == "A":
        est_unidad_usuario.delete()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Eliminada asignación {est_unidad_usuario.id}"),
            url=url_for("est_unidades_usuarios.detail", est_unidad_usuario_id=est_unidad_usuario.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_unidades_usuarios.detail", est_unidad_usuario_id=est_unidad_usuario.id))


@est_unidades_usuarios.route("/est_unidades_usuarios/recuperar/<int:est_unidad_usuario_id>")
@permission_required(MODULO, Permiso.ADMINISTRAR)
def recover(est_unidad_usuario_id):
    """Recuperar asignación"""
    est_unidad_usuario = EstUnidadUsuario.query.get_or_404(est_unidad_usuario_id)
    if est_unidad_usuario.estatus == "B":
        est_unidad_usuario.recover()
        bitacora = Bitacora(
            modulo=Modulo.query.filter_by(nombre=MODULO).first(),
            usuario=current_user,
            descripcion=safe_message(f"Recuperada asignación {est_unidad_usuario.id}"),
            url=url_for("est_unidades_usuarios.detail", est_unidad_usuario_id=est_unidad_usuario.id),
        )
        bitacora.save()
        flash(bitacora.descripcion, "success")
    return redirect(url_for("est_unidades_usuarios.detail", est_unidad_usuario_id=est_unidad_usuario.id))
