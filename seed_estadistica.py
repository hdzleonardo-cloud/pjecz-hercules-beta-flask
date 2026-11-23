"""
Script para cargar datos ficticios en el módulo de Estadística.
Ejecutar desde la raíz del proyecto con el .venv activo:
  python seed_estadistica.py
"""
from datetime import date
from dotenv import load_dotenv
load_dotenv(".env")

from pjecz_hercules_beta_flask.main import app
from pjecz_hercules_beta_flask.blueprints.autoridades.models import Autoridad
from pjecz_hercules_beta_flask.blueprints.est_clases.models import EstClase
from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable
from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
from pjecz_hercules_beta_flask.blueprints.est_unidades_variables.models import EstUnidadVariable
from pjecz_hercules_beta_flask.blueprints.est_entregas.models import EstEntrega
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios.models import EstEntregaEnvio
from pjecz_hercules_beta_flask.blueprints.est_entregas_envios_datos.models import EstEntregaEnvioDato

with app.app_context():

    # ── PASO 1: Clases ────────────────────────────────────────────────────────
    print("\n[1/6] Creando clases...")
    clases_data = [
        ("JUZGADO",    "Juzgado de Primera Instancia"),
        ("TRIBUNAL",   "Tribunal de Alzada"),
        ("SALA",       "Sala Regional"),
    ]
    clases = {}
    for clave, desc in clases_data:
        obj = EstClase.query.filter_by(clave=clave).first()
        if not obj:
            obj = EstClase(clave=clave, descripcion=desc)
            obj.save()
            print(f"  + {clave}: {desc}")
        else:
            print(f"  ~ ya existe: {clave}")
        clases[clave] = obj

    # ── PASO 2: Variables ─────────────────────────────────────────────────────
    print("\n[2/6] Creando variables...")
    variables_data = [
        ("EXP_RECIBIDOS",  "Expedientes recibidos",     "INT",     "expedientes"),
        ("EXP_RESUELTOS",  "Expedientes resueltos",     "INT",     "expedientes"),
        ("AUDIENCIAS",     "Audiencias celebradas",     "INT",     "audiencias"),
        ("SENTENCIAS",     "Sentencias emitidas",       "INT",     "sentencias"),
        ("ACUERDOS",       "Acuerdos dictados",         "INT",     "acuerdos"),
    ]
    variables = {}
    for clave, desc, tipo, unidad in variables_data:
        obj = EstVariable.query.filter_by(clave=clave).first()
        if not obj:
            obj = EstVariable(clave=clave, descripcion=desc, tipo_dato=tipo, unidad_medida=unidad)
            obj.save()
            print(f"  + {clave}: {desc}")
        else:
            print(f"  ~ ya existe: {clave}")
        variables[clave] = obj

    # ── PASO 3: Unidades ──────────────────────────────────────────────────────
    print("\n[3/6] Creando unidades...")
    # Usamos la primera autoridad disponible como ejemplo
    autoridad = Autoridad.query.filter(Autoridad.estatus == "A").first()
    if not autoridad:
        print("  ERROR: No hay autoridades en la BD. Saltando unidades.")
        raise SystemExit(1)

    unidades_data = [
        ("JUZ-01", "Primer Juzgado Civil",             "JUZGADO"),
        ("JUZ-02", "Segundo Juzgado Familiar",         "JUZGADO"),
        ("JUZ-03", "Tercer Juzgado Penal",             "JUZGADO"),
        ("TRIB-01","Primer Tribunal Colegiado",        "TRIBUNAL"),
        ("SALA-01","Sala Civil Regional Saltillo",     "SALA"),
    ]
    unidades = {}
    for clave, desc, clase_clave in unidades_data:
        obj = EstUnidad.query.filter_by(clave=clave).first()
        if not obj:
            obj = EstUnidad(
                clave=clave,
                descripcion=desc,
                autoridad=autoridad,
                est_clase=clases[clase_clave],
            )
            obj.save()
            print(f"  + {clave}: {desc}")
        else:
            print(f"  ~ ya existe: {clave}")
        unidades[clave] = obj

    # ── PASO 4: Asignar variables a cada unidad ───────────────────────────────
    print("\n[4/6] Asignando variables a unidades...")
    for u_clave, unidad in unidades.items():
        for v_clave, variable in variables.items():
            existe = EstUnidadVariable.query.filter_by(
                est_unidad_id=unidad.id,
                est_variable_id=variable.id,
            ).first()
            if not existe:
                EstUnidadVariable(
                    est_unidad=unidad,
                    est_variable=variable,
                    obligatorio=True,
                ).save()
                print(f"  + {u_clave} → {v_clave}")
            else:
                print(f"  ~ ya asignada: {u_clave} → {v_clave}")

    # ── PASO 5: Periodo de entrega ────────────────────────────────────────────
    print("\n[5/6] Creando periodo de entrega...")
    entrega = EstEntrega.query.filter_by(clave="2026-10").first()
    if not entrega:
        entrega = EstEntrega(
            clave="2026-10",
            descripcion="Octubre 2026",
            fecha_inicio=date(2026, 10, 1),
            fecha_termino=date(2026, 10, 31),
            estado="ABIERTO",
        )
        entrega.save()
        print("  + Periodo: Octubre 2026 (ABIERTO)")
    else:
        print("  ~ ya existe: 2026-10")

    # ── PASO 6: Envíos con datos ficticios ───────────────────────────────────
    print("\n[6/6] Creando envíos y datos estadísticos ficticios...")
    # Valores inventados por unidad
    datos_ficticios = {
        "JUZ-01":  {"EXP_RECIBIDOS": 120, "EXP_RESUELTOS": 95,  "AUDIENCIAS": 40, "SENTENCIAS": 30, "ACUERDOS": 200},
        "JUZ-02":  {"EXP_RECIBIDOS": 85,  "EXP_RESUELTOS": 70,  "AUDIENCIAS": 25, "SENTENCIAS": 18, "ACUERDOS": 150},
        "JUZ-03":  {"EXP_RECIBIDOS": 60,  "EXP_RESUELTOS": 55,  "AUDIENCIAS": 30, "SENTENCIAS": 22, "ACUERDOS": 130},
        "TRIB-01": {"EXP_RECIBIDOS": 45,  "EXP_RESUELTOS": 40,  "AUDIENCIAS": 15, "SENTENCIAS": 35, "ACUERDOS": 90},
        "SALA-01": {"EXP_RECIBIDOS": 30,  "EXP_RESUELTOS": 28,  "AUDIENCIAS": 10, "SENTENCIAS": 25, "ACUERDOS": 60},
    }
    for u_clave, valores in datos_ficticios.items():
        unidad = unidades[u_clave]
        # Crear o buscar el envio de esta unidad para el periodo
        envio = EstEntregaEnvio.query.filter_by(
            est_entrega_id=entrega.id,
            est_unidad_id=unidad.id,
        ).first()
        if not envio:
            envio = EstEntregaEnvio(
                est_entrega=entrega,
                est_unidad=unidad,
                estado="APROBADO",
            )
            envio.save()
            print(f"  + Envío creado para {u_clave}")
        else:
            print(f"  ~ Envío ya existe para {u_clave}")
        # Cargar los datos de cada variable
        for v_clave, valor in valores.items():
            variable = variables[v_clave]
            dato = EstEntregaEnvioDato.query.filter_by(
                est_entrega_envio_id=envio.id,
                est_variable_id=variable.id,
            ).first()
            if not dato:
                EstEntregaEnvioDato(
                    est_entrega_envio=envio,
                    est_variable=variable,
                    valor_entero=valor,
                ).save()
                print(f"    + {v_clave} = {valor}")
            else:
                print(f"    ~ ya existe: {v_clave}")

    print("\n" + "=" * 50)
    print("¡DATOS FICTICIOS CARGADOS!")
    print("Ahora ve a http://127.0.0.1:5000/est_entregas")
    print("=" * 50)
