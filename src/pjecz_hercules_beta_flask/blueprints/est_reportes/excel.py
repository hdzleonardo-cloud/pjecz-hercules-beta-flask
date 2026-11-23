"""
EstReportes, generación de archivos Excel
"""

from io import BytesIO
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from pjecz_hercules_beta_flask.blueprints.est_entregas.models import EstEntrega
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.models import EstEntregaEnvio
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios_datos.models import EstEntregaEnvioDato
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable


def generar_excel_consolidado(est_entrega: EstEntrega, est_clase_id: int | None = None) -> BytesIO:
    """Generar libro Excel (.xlsx) con el reporte de consolidación de estadística"""
    wb = Workbook()

    # Estilos institucionales
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    title_font = Font(name="Calibri", size=14, bold=True, color="1F4E79")
    subtitle_font = Font(name="Calibri", size=10, italic=True, color="595959")
    bold_font = Font(name="Calibri", size=11, bold=True)
    regular_font = Font(name="Calibri", size=11)

    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    summary_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    total_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

    thin_border = Border(
        left=Side(style="thin", color="D3D3D3"),
        right=Side(style="thin", color="D3D3D3"),
        top=Side(style="thin", color="D3D3D3"),
        bottom=Side(style="thin", color="D3D3D3"),
    )
    double_bottom_border = Border(
        left=Side(style="thin", color="D3D3D3"),
        right=Side(style="thin", color="D3D3D3"),
        top=Side(style="thin", color="D3D3D3"),
        bottom=Side(style="double", color="000000"),
    )

    # -------------------------------------------------------------
    # 1. Pestaña: Resumen Ejecutivo
    # -------------------------------------------------------------
    ws_resumen = wb.active
    ws_resumen.title = "Resumen Ejecutivo"
    ws_resumen.views.sheetView[0].showGridLines = True

    ws_resumen.append(["PODER JUDICIAL DEL ESTADO DE COAHUILA DE ZARAGOZA"])
    ws_resumen.append(["SECRETARÍA TÉCNICA Y DE PLANEACIÓN - UNIDAD DE ESTADÍSTICA"])
    ws_resumen.append([f"INFORME DE CONSOLIDACIÓN DE ESTADÍSTICA: {est_entrega.descripcion} ({est_entrega.clave})"])
    ws_resumen.append([f"Generado el: {datetime.now().strftime('%Y-%m-%d %H:%M')}"])
    ws_resumen.append([])

    ws_resumen["A1"].font = title_font
    ws_resumen["A2"].font = bold_font
    ws_resumen["A3"].font = bold_font
    ws_resumen["A4"].font = subtitle_font

    # Estadísticas de avance
    query_envios = EstEntregaEnvio.query.filter_by(est_entrega_id=est_entrega.id, estatus="A")
    if est_clase_id:
        query_envios = query_envios.join(EstUnidad).filter(EstUnidad.est_clase_id == est_clase_id)

    envios = query_envios.all()
    total_envios = len(envios)
    aprobados = sum(1 for e in envios if e.estado == "APROBADO")
    en_revision = sum(1 for e in envios if e.estado == "EN_REVISION")
    rechazados = sum(1 for e in envios if e.estado == "RECHAZADO")
    pendientes = sum(1 for e in envios if e.estado == "PENDIENTE")

    pct_aprobado = round((aprobados / total_envios * 100), 1) if total_envios > 0 else 0

    ws_resumen.append(["Métrica de Entrega", "Valor"])
    ws_resumen.append(["Periodo de Entrega", est_entrega.clave])
    ws_resumen.append(["Descripción", est_entrega.descripcion])
    ws_resumen.append(["Fecha de Inicio", est_entrega.fecha_inicio.strftime("%Y-%m-%d")])
    ws_resumen.append(["Fecha de Término", est_entrega.fecha_termino.strftime("%Y-%m-%d")])
    ws_resumen.append(["Estado del Periodo", est_entrega.estado])
    ws_resumen.append(["Total de Unidades Obligadas", total_envios])
    ws_resumen.append(["Informes Aprobados", aprobados])
    ws_resumen.append(["Informes en Revisión", en_revision])
    ws_resumen.append(["Informes Rechazados", rechazados])
    ws_resumen.append(["Informes Pendientes", pendientes])
    ws_resumen.append(["Porcentaje de Cumplimiento", f"{pct_aprobado}%"])

    for row in ws_resumen.iter_rows(min_row=6, max_row=6, min_col=1, max_col=2):
        for cell in row:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")

    for row in ws_resumen.iter_rows(min_row=7, max_row=18, min_col=1, max_col=2):
        for cell in row:
            cell.font = regular_font
            cell.border = thin_border

    # -------------------------------------------------------------
    # 2. Pestaña: Totales por Variable
    # -------------------------------------------------------------
    ws_variables = wb.create_sheet(title="Totales por Variable")
    ws_variables.views.sheetView[0].showGridLines = True

    ws_variables.append(["Clave", "Descripción de la Variable", "Tipo de Dato", "Unidad de Medida", "Entidades Reportaron", "Suma Total", "Promedio"])
    for cell in ws_variables[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Obtener todas las variables utilizadas
    envios_aprobados_ids = [e.id for e in envios if e.estado == "APROBADO"]
    datos_aprobados = EstEntregaEnvioDato.query.filter(
        EstEntregaEnvioDato.est_entrega_envio_id.in_(envios_aprobados_ids),
        EstEntregaEnvioDato.estatus == "A",
    ).all() if envios_aprobados_ids else []

    # Agrupar por variable
    datos_por_var: dict[int, list[EstEntregaEnvioDato]] = {}
    for d in datos_aprobados:
        datos_por_var.setdefault(d.est_variable_id, []).append(d)

    todas_variables = EstVariable.query.filter_by(estatus="A").order_by(EstVariable.clave).all()
    for var in todas_variables:
        datos_v = datos_por_var.get(var.id, [])
        conteo = len(datos_v)
        suma_val = None
        promedio_val = None

        if var.tipo_dato in ["INT", "DECIMAL"]:
            nums = [d.valor_numerico for d in datos_v if d.valor_numerico is not None]
            if nums:
                suma_val = float(sum(nums))
                promedio_val = round(suma_val / len(nums), 2)

        ws_variables.append([
            var.clave,
            var.descripcion,
            var.tipo_dato,
            var.unidad_medida,
            conteo,
            suma_val if suma_val is not None else "",
            promedio_val if promedio_val is not None else "",
        ])

    for row in ws_variables.iter_rows(min_row=2, max_row=ws_variables.max_row, min_col=1, max_col=7):
        for cell in row:
            cell.font = regular_font
            cell.border = thin_border
            if cell.column in [5, 6, 7]:
                cell.alignment = Alignment(horizontal="right")

    # -------------------------------------------------------------
    # 3. Pestaña: Matriz Consolidada
    # -------------------------------------------------------------
    ws_matriz = wb.create_sheet(title="Matriz Consolidada")
    ws_matriz.views.sheetView[0].showGridLines = True

    # Columnas fijas
    headers = ["Unidad Clave", "Unidad Descripción", "Autoridad", "Clase", "Estado Envío", "Fecha Envío"]
    vars_en_orden = [v for v in todas_variables]
    for v in vars_en_orden:
        headers.append(f"{v.clave}\n({v.unidad_medida or v.tipo_dato})")

    ws_matriz.append(headers)
    for cell in ws_matriz[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Filas: Envíos
    # Indexar datos por (envio_id, variable_id)
    mapa_datos = {(d.est_entrega_envio_id, d.est_variable_id): d for d in datos_aprobados}

    # Sumadores por variable
    sumas_col: dict[int, float] = {v.id: 0.0 for v in vars_en_orden if v.tipo_dato in ["INT", "DECIMAL"]}

    for e in envios:
        fila = [
            e.est_unidad.clave if e.est_unidad else "",
            e.est_unidad.descripcion if e.est_unidad else "",
            e.est_unidad.autoridad.clave if (e.est_unidad and e.est_unidad.autoridad) else "",
            e.est_unidad.est_clase.clave if (e.est_unidad and e.est_unidad.est_clase) else "",
            e.estado,
            e.fecha_envio.strftime("%Y-%m-%d %H:%M") if e.fecha_envio else "",
        ]
        for v in vars_en_orden:
            d = mapa_datos.get((e.id, v.id))
            if not d:
                fila.append("")
                continue
            if v.tipo_dato in ["INT", "DECIMAL"]:
                val = float(d.valor_numerico) if d.valor_numerico is not None else ""
                if isinstance(val, (int, float)):
                    sumas_col[v.id] += val
                fila.append(val)
            elif v.tipo_dato == "BOOLEAN":
                fila.append("SI" if d.valor_booleano else "NO")
            else:
                fila.append(d.valor_texto or "")

        ws_matriz.append(fila)

    # Fila de totales
    fila_totales = ["TOTALES", "", "", "", "", ""]
    for v in vars_en_orden:
        if v.tipo_dato in ["INT", "DECIMAL"]:
            fila_totales.append(sumas_col[v.id])
        else:
            fila_totales.append("")
    ws_matriz.append(fila_totales)

    # Aplicar formato a matriz
    for row in ws_matriz.iter_rows(min_row=2, max_row=ws_matriz.max_row - 1, min_col=1, max_col=len(headers)):
        for cell in row:
            cell.font = regular_font
            cell.border = thin_border

    # Formato a fila de totales
    for cell in ws_matriz[ws_matriz.max_row]:
        cell.font = bold_font
        cell.fill = total_fill
        cell.border = double_bottom_border

    # Autoajustar anchos de columnas en todas las hojas
    for ws in [ws_resumen, ws_variables, ws_matriz]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or "")
                # Si tiene saltos de línea tomar el renglón más largo
                lines = val_str.split("\n")
                line_len = max(len(l) for l in lines) if lines else 0
                if line_len > max_len:
                    max_len = line_len
            ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 40)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
