"""
EstReportes, vistas
"""

from decimal import Decimal
from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from sqlalchemy import text

from pjecz_hercules_beta_flask.config.extensions import database
from pjecz_hercules_beta_flask.blueprints.est_clases.models import EstClase
from pjecz_hercules_beta_flask.blueprints.est_entregas.models import EstEntrega
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.models import EstEntregaEnvio
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios_datos.models import EstEntregaEnvioDato
from pjecz_hercules_beta_flask.blueprints.est_reportes.excel import generar_excel_consolidado
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.usuarios.decorators import permission_required

MODULO = "EST REPORTES"

est_reportes = Blueprint("est_reportes", __name__, template_folder="templates")


@est_reportes.before_request
@login_required
@permission_required(MODULO, Permiso.VER)
def before_request():
    """Permiso por defecto"""


@est_reportes.route("/est_reportes")
def index():
    """Tablero general de reportes y avance de estadística"""
    entregas = EstEntrega.query.filter_by(estatus="A").order_by(EstEntrega.clave.desc()).all()

    # Si se selecciona una entrega en particular, o tomar la más reciente
    entrega_id_sel = request.args.get("est_entrega_id", type=int)
    entrega_sel = None
    if entrega_id_sel:
        entrega_sel = EstEntrega.query.get(entrega_id_sel)
    if not entrega_sel and entregas:
        entrega_sel = entregas[0]

    metricas = {
        "total_unidades": 0,
        "aprobados": 0,
        "en_revision": 0,
        "rechazados": 0,
        "pendientes": 0,
        "porcentaje_cumplimiento": 0.0,
    }

    avances_por_clase = []

    if entrega_sel:
        envios = EstEntregaEnvio.query.filter_by(est_entrega_id=entrega_sel.id, estatus="A").all()
        total = len(envios)
        aprobados = sum(1 for e in envios if e.estado == "APROBADO")
        en_revision = sum(1 for e in envios if e.estado == "EN_REVISION")
        rechazados = sum(1 for e in envios if e.estado == "RECHAZADO")
        pendientes = sum(1 for e in envios if e.estado == "PENDIENTE")

        pct = round((aprobados / total * 100), 1) if total > 0 else 0.0

        metricas = {
            "total_unidades": total,
            "aprobados": aprobados,
            "en_revision": en_revision,
            "rechazados": rechazados,
            "pendientes": pendientes,
            "porcentaje_cumplimiento": pct,
        }

        # Desglose por Clase
        clases = EstClase.query.filter_by(estatus="A").order_by(EstClase.clave).all()
        for clase in clases:
            envios_clase = [e for e in envios if e.est_unidad and e.est_unidad.est_clase_id == clase.id]
            total_c = len(envios_clase)
            aprob_c = sum(1 for e in envios_clase if e.estado == "APROBADO")
            pct_c = round((aprob_c / total_c * 100), 1) if total_c > 0 else 0.0
            if total_c > 0:
                avances_por_clase.append(
                    {
                        "clase": clase,
                        "total": total_c,
                        "aprobados": aprob_c,
                        "pendientes": total_c - aprob_c,
                        "porcentaje": pct_c,
                    }
                )

    return render_template(
        "est_reportes/index.jinja2",
        titulo="Reportes y Consolidación de Estadística",
        entregas=entregas,
        entrega_sel=entrega_sel,
        metricas=metricas,
        avances_por_clase=avances_por_clase,
    )


@est_reportes.route("/est_reportes/consolidado/<int:est_entrega_id>")
def consolidado(est_entrega_id):
    """Pantalla interactiva de visualización de datos consolidados por periodo"""
    entrega = EstEntrega.query.get_or_404(est_entrega_id)
    est_clase_id = request.args.get("est_clase_id", type=int)

    # Filtrar envíos
    query_envios = EstEntregaEnvio.query.filter_by(est_entrega_id=entrega.id, estatus="A")
    if est_clase_id:
        query_envios = query_envios.join(EstUnidad).filter(EstUnidad.est_clase_id == est_clase_id)

    envios = query_envios.order_by(EstEntregaEnvio.id).all()
    envios_aprobados = [e for e in envios if e.estado == "APROBADO"]

    # Variables activas
    variables = EstVariable.query.filter_by(estatus="A").order_by(EstVariable.clave).all()

    # Mapeo de datos (envio_id, variable_id) -> dato
    envios_aprobados_ids = [e.id for e in envios_aprobados]
    datos_aprobados = EstEntregaEnvioDato.query.filter(
        EstEntregaEnvioDato.est_entrega_envio_id.in_(envios_aprobados_ids),
        EstEntregaEnvioDato.estatus == "A",
    ).all() if envios_aprobados_ids else []

    mapa_datos = {(d.est_entrega_envio_id, d.est_variable_id): d for d in datos_aprobados}

    # Calcular sumas por variable numérica
    totales_por_variable: dict[int, Decimal] = {}
    for var in variables:
        if var.tipo_dato in ["INT", "DECIMAL"]:
            suma = Decimal("0")
            for e in envios_aprobados:
                d = mapa_datos.get((e.id, var.id))
                if d and d.valor_numerico is not None:
                    suma += d.valor_numerico
            totales_por_variable[var.id] = suma

    clases = EstClase.query.filter_by(estatus="A").order_by(EstClase.clave).all()

    return render_template(
        "est_reportes/consolidado.jinja2",
        titulo=f"Consolidado: {entrega.clave}",
        entrega=entrega,
        envios=envios,
        envios_aprobados=envios_aprobados,
        variables=variables,
        mapa_datos=mapa_datos,
        totales_por_variable=totales_por_variable,
        clases=clases,
        est_clase_id_sel=est_clase_id,
    )


@est_reportes.route("/est_reportes/descargar_excel/<int:est_entrega_id>")
def descargar_excel(est_entrega_id):
    """Descarga de la consolidación en archivo Excel (.xlsx)"""
    entrega = EstEntrega.query.get_or_404(est_entrega_id)
    est_clase_id = request.args.get("est_clase_id", type=int)

    archivo_excel = generar_excel_consolidado(entrega, est_clase_id=est_clase_id)
    nombre_descarga = f"Consolidado_Estadistica_{entrega.clave}.xlsx"

    return send_file(
        archivo_excel,
        download_name=nombre_descarga,
        as_attachment=True,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@est_reportes.route("/est_reportes/refrescar/<int:est_entrega_id>")
@permission_required(MODULO, Permiso.MODIFICAR)
def refrescar(est_entrega_id):
    """Refrescar la vista materializada o cache de consolidación"""
    entrega = EstEntrega.query.get_or_404(est_entrega_id)

    # Si en PostgreSQL existe la vista materializada est_mv_consolidado, refrescarla concurrentemente
    try:
        database.session.execute(text("REFRESH MATERIALIZED VIEW CONCURRENTLY est_mv_consolidado;"))
        database.session.commit()
    except Exception:
        database.session.rollback()

    flash(f"Se ha actualizado la consolidación para el periodo {entrega.clave}.", "success")
    return redirect(url_for("est_reportes.consolidado", est_entrega_id=entrega.id))
