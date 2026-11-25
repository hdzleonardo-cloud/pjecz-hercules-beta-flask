"""
CLI DB
"""

import csv
import os
import sys
from datetime import datetime
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from rich.console import Console
from rich.progress import Progress
from sqlalchemy import text
from typer import Typer

from pjecz_hercules_beta_flask.blueprints.autoridades.models import Autoridad
from pjecz_hercules_beta_flask.blueprints.dgt_depositos.models import DgtDepositos
from pjecz_hercules_beta_flask.blueprints.dgt_rutas.models import DgtRuta
from pjecz_hercules_beta_flask.blueprints.dgt_tipos.models import DgtTipo
from pjecz_hercules_beta_flask.blueprints.distritos.models import Distrito
from pjecz_hercules_beta_flask.blueprints.domicilios.models import Domicilio
from pjecz_hercules_beta_flask.blueprints.estados.models import Estado
from pjecz_hercules_beta_flask.blueprints.materias.models import Materia
from pjecz_hercules_beta_flask.blueprints.modulos.models import Modulo
from pjecz_hercules_beta_flask.blueprints.municipios.models import Municipio
from pjecz_hercules_beta_flask.blueprints.oficinas.models import Oficina
from pjecz_hercules_beta_flask.blueprints.permisos.models import Permiso
from pjecz_hercules_beta_flask.blueprints.roles.models import Rol
from pjecz_hercules_beta_flask.blueprints.usuarios.models import Usuario
from pjecz_hercules_beta_flask.blueprints.usuarios_roles.models import UsuarioRol
from pjecz_hercules_beta_flask.config.extensions import database, pwd_context
from pjecz_hercules_beta_flask.lib.pwgen import generar_contrasena
from pjecz_hercules_beta_flask.lib.safe_string import safe_clave, safe_email, safe_string
from pjecz_hercules_beta_flask.main import app

# Rutas a los archivos CSV
AUTORIDADES_CSV = "seed/autoridades.csv"
DGT_DEPOSITOS_CSV = "seed/dgt_depositos.csv"
DGT_RUTAS_CSV = "seed/dgt_rutas.csv"
DGT_TIPOS_CSV = "seed/dgt_tipos.csv"
DISTRITOS_CSV = "seed/distritos.csv"
DOMICILIOS_CSV = "seed/domicilios.csv"
ESTADOS_CSV = "seed/estados.csv"
MATERIAS_CSV = "seed/materias.csv"
MUNICIPIOS_CSV = "seed/municipios.csv"
MODULOS_CSV = "seed/modulos.csv"
OFICINAS_CSV = "seed/oficinas.csv"
PERMISOS_CSV = "seed/roles_permisos.csv"
ROLES_CSV = "seed/roles_permisos.csv"
USUARIOS_CSV = "seed/usuarios_roles.csv"
USUARIOS_ROLES_CSV = "seed/usuarios_roles.csv"

# Cargar variables de entorno
load_dotenv()
DEPLOYMENT_ENVIRONMENT = os.getenv("DEPLOYMENT_ENVIRONMENT", "DEVELOPMENT").upper()
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME")
PRODUCTION_DB_USER = os.getenv("PRODUCTION_DB_USER")
PRODUCTION_DB_PASS = os.getenv("PRODUCTION_DB_PASS")
PRODUCTION_DB_HOST = os.getenv("PRODUCTION_DB_HOST")
PRODUCTION_DB_PORT = int(os.getenv("PRODUCTION_DB_PORT", "5432"))
PRODUCTION_DB_NAME = os.getenv("PRODUCTION_DB_NAME")

# Inicializar la aplicación
# app = create_app()
app.app_context().push()

db = Typer()


def alimentar_estados():
    """Alimentar Estados"""
    console = Console()
    ruta = Path(ESTADOS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando estados...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            estado_id = int(row["estado_id"])
            clave = safe_clave(row["clave"])
            nombre = safe_string(row["nombre"], save_enie=True)
            estatus = row["estatus"]
            if estado_id != contador + 1:
                console.print(f"[red]ERROR: estado_id {estado_id} no es consecutivo")
                sys.exit(1)
            Estado(
                clave=clave,
                nombre=nombre,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} estados alimentados.")


def alimentar_municipios():
    """Alimentar Municipios"""
    console = Console()
    ruta = Path(MUNICIPIOS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando municipios...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            municipio_id = int(row["municipio_id"])
            estado_id = int(row["estado_id"])
            clave = safe_clave(row["clave"])
            nombre = safe_string(row["nombre"], save_enie=True)
            estatus = row["estatus"]
            if municipio_id != contador + 1:
                console.print(f"[red]ERROR: municipio_id {municipio_id} no es consecutivo")
                sys.exit(1)
            Municipio(
                estado_id=estado_id,
                clave=clave,
                nombre=nombre,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} municipios alimentados.")


def alimentar_materias():
    """Alimentar Materias"""
    console = Console()
    ruta = Path(MATERIAS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando materias...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            materia_id = int(row["materia_id"])
            clave = row["clave"]
            nombre = safe_string(row["nombre"], save_enie=True)
            descripcion = safe_string(row["descripcion"], max_len=1024, do_unidecode=False, save_enie=True)
            en_sentencias = row["en_sentencias"] == "1"
            estatus = row["estatus"]
            if materia_id != contador + 1:
                console.print(f"[red]ERROR: materia_id {materia_id} no es consecutivo")
                sys.exit(1)
            Materia(
                clave=clave,
                nombre=nombre,
                descripcion=descripcion,
                en_sentencias=en_sentencias,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} materias alimentadas.")


def alimentar_modulos():
    """Alimentar Modulos"""
    console = Console()
    ruta_csv = Path(MODULOS_CSV)
    if not ruta_csv.exists():
        console.print(f"[red]ERROR: {ruta_csv.name} no se encontró.")
        sys.exit(1)
    if not ruta_csv.is_file():
        console.print(f"[red]ERROR: {ruta_csv.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando modulos...")
    contador = 0
    with open(ruta_csv, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            modulo_id = int(row["modulo_id"])
            nombre = safe_string(row["nombre"], save_enie=True)
            nombre_corto = safe_string(row["nombre_corto"], do_unidecode=False, save_enie=True, to_uppercase=False)
            icono = row["icono"]
            ruta = row["ruta"]
            en_navegacion = row["en_navegacion"] == "1"
            en_plataforma_carina = row["en_plataforma_carina"] == "1"
            en_plataforma_hercules = row["en_plataforma_hercules"] == "1"
            en_plataforma_hercules_beta = row["en_plataforma_hercules_beta"] == "1"
            en_plataforma_web = row["en_plataforma_web"] == "1"
            en_portal_notarias = row["en_portal_notarias"] == "1"
            estatus = row["estatus"]
            if modulo_id != contador + 1:
                console.print(f"[red]ERROR: modulo_id {modulo_id} no es consecutivo")
                sys.exit(1)
            Modulo(
                nombre=nombre,
                nombre_corto=nombre_corto,
                icono=icono,
                ruta=ruta,
                en_navegacion=en_navegacion,
                en_plataforma_carina=en_plataforma_carina,
                en_plataforma_hercules=en_plataforma_hercules,
                en_plataforma_hercules_beta=en_plataforma_hercules_beta,
                en_plataforma_web=en_plataforma_web,
                en_portal_notarias=en_portal_notarias,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} modulos alimentados.")


def alimentar_roles():
    """Alimentar Roles"""
    console = Console()
    ruta = Path(ROLES_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando roles...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            rol_id = int(row["rol_id"])
            nombre = safe_string(row["nombre"], save_enie=True)
            estatus = row["estatus"]
            if rol_id != contador + 1:
                console.print(f"[red]ERROR: rol_id {rol_id} no es consecutivo")
                sys.exit(1)
            Rol(
                nombre=nombre,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} roles alimentados.")


def alimentar_permisos():
    """Alimentar Permisos"""
    console = Console()
    ruta = Path(PERMISOS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    modulos = Modulo.query.all()
    if len(modulos) == 0:
        console.print("[red]ERROR: No hay modulos alimentados.")
        sys.exit(1)
    console.print("Alimentando permisos...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            rol_id = int(row["rol_id"])
            estatus = row["estatus"]
            rol = Rol.query.get(rol_id)
            if rol is None:
                console.print(f"[red]ERROR: rol_id {rol_id} no existe")
                sys.exit(1)
            for modulo in modulos:
                columna = modulo.nombre.lower()
                if columna not in row:
                    continue
                if row[columna] == "":
                    continue
                try:
                    nivel = int(row[columna])
                except ValueError:
                    nivel = 0
                if nivel < 0:
                    nivel = 0
                if nivel > 4:
                    nivel = 4
                Permiso(
                    rol=rol,
                    modulo=modulo,
                    nivel=nivel,
                    nombre=f"{rol.nombre} puede {Permiso.NIVELES[nivel]} en {modulo.nombre}",
                    estatus=estatus,
                ).save()
            contador += 1
    console.print(f"[green]{contador} permisos alimentados.")


def alimentar_distritos():
    """Alimentar Distritos"""
    console = Console()
    ruta = Path(DISTRITOS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando distritos...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            distrito_id = int(row["distrito_id"])
            clave = safe_clave(row["clave"])
            nombre = safe_string(row["nombre"], save_enie=True)
            nombre_corto = safe_string(row["nombre_corto"], save_enie=True)
            es_distrito_judicial = row["es_distrito_judicial"] == "1"
            es_distrito = row["es_distrito_judicial"] == "1"
            es_jurisdiccional = row["es_distrito_judicial"] == "1"
            estatus = row["estatus"]
            if distrito_id != contador + 1:
                console.print(f"[red]ERROR: distrito_id {distrito_id} no es consecutivo")
                sys.exit(1)
            Distrito(
                clave=clave,
                nombre=nombre,
                nombre_corto=nombre_corto,
                es_distrito_judicial=es_distrito_judicial,
                es_distrito=es_distrito,
                es_jurisdiccional=es_jurisdiccional,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} distritos alimentados.")


def alimentar_autoridades():
    """Alimentar Autoridades"""
    console = Console()
    ruta = Path(AUTORIDADES_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    distrito_nd = Distrito.query.filter_by(clave="ND").first()
    if distrito_nd is None:
        console.print("[red]ERROR: No se encontró el distrito 'ND'.")
        sys.exit(1)
    materia_nd = Materia.query.filter_by(clave="ND").first()
    if materia_nd is None:
        console.print("[red]ERROR: No se encontró la materia 'ND'.")
        sys.exit(1)
    municipio_default = Municipio.query.filter_by(estado_id=5, clave="030").first()  # Coahuila de Zaragoza, Saltillo
    if municipio_default is None:
        console.print("[red]ERROR: No se encontró el municipio 'Coahuila de Zaragoza, Saltillo'.")
        sys.exit(1)
    console.print("Alimentando autoridades...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            # Si autoridad_id NO es consecutivo, se inserta una autoridad "NO EXISTE"
            autoridad_id = int(row["autoridad_id"])
            while autoridad_id > contador + 1:
                Autoridad(
                    distrito_id=distrito_nd.id,
                    materia_id=materia_nd.id,
                    municipio_id=municipio_default.id,
                    clave=f"NE-{contador}",
                    descripcion="NO EXISTE",
                    descripcion_corta="NO EXISTE",
                    es_archivo_solicitante=False,
                    es_cemasc=False,
                    es_defensoria=False,
                    es_extinto=False,
                    es_jurisdiccional=False,
                    es_notaria=False,
                    es_organo_especializado=False,
                    es_revisor_escrituras=False,
                    organo_jurisdiccional="NO DEFINIDO",
                    directorio_edictos="",
                    directorio_glosas="",
                    directorio_listas_de_acuerdos="",
                    directorio_sentencias="",
                    audiencia_categoria="NO DEFINIDO",
                    limite_dias_listas_de_acuerdos=0,
                    datawarehouse_id=0,
                    sede="ND",
                    estatus="B",
                ).save()
                contador += 1
            distrito_id = int(row["distrito_id"])
            materia_id = int(row["materia_id"])
            municipio_id = int(row["municipio_id"])
            distrito = Distrito.query.get(distrito_id)
            if distrito is None:
                console.print(f"[red]AVISO: distrito_id {distrito_id} no existe")
                sys.exit(1)
            materia = Materia.query.get(materia_id)
            if materia is None:
                console.print(f"[red]AVISO: materia_id {materia_id} no existe")
                sys.exit(1)
            municipio = Municipio.query.get(municipio_id)
            if municipio is None:
                console.print(f"[red]AVISO: municipio_id {municipio_id} no existe")
                sys.exit(1)
            clave = safe_clave(row["clave"])
            datawarehouse_id = int(row["datawarehouse_id"]) if row["datawarehouse_id"].isdigit() else 0
            datawarehouse_id_saji = int(row["datawarehouse_id_saji"]) if row["datawarehouse_id_saji"].isdigit() else 0
            descripcion = safe_string(row["descripcion"], save_enie=True)
            descripcion_corta = safe_string(row["descripcion_corta"], save_enie=True)
            es_archivo_solicitante = row["es_archivo_solicitante"] == "1"
            es_cemasc = row["es_archivo_solicitante"] == "1"
            es_defensoria = row["es_archivo_solicitante"] == "1"
            es_extinto = row["es_archivo_solicitante"] == "1"
            es_jurisdiccional = row["es_jurisdiccional"] == "1"
            es_notaria = row["es_notaria"] == "1"
            es_organo_especializado = row["es_organo_especializado"] == "1"
            es_revisor_escrituras = row["es_revisor_escrituras"] == "1"
            es_vsp_digitalizaciones = row["es_vsp_digitalizaciones"] == "1"
            organo_jurisdiccional = safe_string(row["organo_jurisdiccional"], save_enie=True)
            directorio_edictos = row["directorio_edictos"]
            directorio_glosas = row["directorio_glosas"]
            directorio_listas_de_acuerdos = row["directorio_listas_de_acuerdos"]
            directorio_sentencias = row["directorio_sentencias"]
            audiencia_categoria = row["audiencia_categoria"]
            limite_dias_listas_de_acuerdos = int(row["limite_dias_listas_de_acuerdos"])
            sede = row["sede"]
            pagina_cabecera_url = row["pagina_cabecera_url"]
            pagina_pie_url = row["pagina_pie_url"]
            tabla_renglon_color = row["tabla_renglon_color"]
            tablero_icono = row["tablero_icono"]
            destinatarios_emails = row["destinatarios_emails"]
            con_copias_emails = row["con_copias_emails"]
            estatus = row["estatus"]
            Autoridad(
                distrito=distrito,
                materia=materia,
                municipio=municipio,
                clave=clave,
                datawarehouse_id=datawarehouse_id,
                datawarehouse_id_saji=datawarehouse_id_saji,
                descripcion=descripcion,
                descripcion_corta=descripcion_corta,
                es_archivo_solicitante=es_archivo_solicitante,
                es_cemasc=es_cemasc,
                es_defensoria=es_defensoria,
                es_extinto=es_extinto,
                es_jurisdiccional=es_jurisdiccional,
                es_notaria=es_notaria,
                es_organo_especializado=es_organo_especializado,
                es_revisor_escrituras=es_revisor_escrituras,
                es_vsp_digitalizaciones=es_vsp_digitalizaciones,
                organo_jurisdiccional=organo_jurisdiccional,
                directorio_edictos=directorio_edictos,
                directorio_glosas=directorio_glosas,
                directorio_listas_de_acuerdos=directorio_listas_de_acuerdos,
                directorio_sentencias=directorio_sentencias,
                audiencia_categoria=audiencia_categoria,
                limite_dias_listas_de_acuerdos=limite_dias_listas_de_acuerdos,
                sede=sede,
                pagina_cabecera_url=pagina_cabecera_url,
                pagina_pie_url=pagina_pie_url,
                tabla_renglon_color=tabla_renglon_color,
                tablero_icono=tablero_icono,
                destinatarios_emails=destinatarios_emails,
                con_copias_emails=con_copias_emails,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} autoridades alimentadas.")


def alimentar_domicilios():
    """Alimentar Domicilios"""
    console = Console()
    ruta = Path(DOMICILIOS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando domicilios...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            domicilio_id = int(row["domicilio_id"])
            distrito_clave = safe_clave(row["distrito_clave"])
            edificio = safe_string(row["edificio"], save_enie=True)
            estado = safe_string(row["estado"], save_enie=True)
            municipio = safe_string(row["municipio"], save_enie=True)
            calle = safe_string(row["calle"], save_enie=True)
            num_ext = safe_string(row["num_ext"], save_enie=True)
            num_int = safe_string(row["num_int"], save_enie=True)
            colonia = safe_string(row["colonia"], save_enie=True)
            cp = int(row["cp"])
            estatus = row["estatus"]
            if domicilio_id != contador + 1:
                console.print(f"[red]ERROR: domicilio_id {domicilio_id} no es consecutivo")
                sys.exit(1)
            distrito = Distrito.query.filter_by(clave=distrito_clave).first()
            if distrito is None:
                console.print(f"[red]ERROR: distrito_clave {distrito_clave} no existe")
                sys.exit(1)
            domicilio = Domicilio(
                distrito=distrito,
                edificio=edificio,
                estado=estado,
                municipio=municipio,
                calle=calle,
                num_ext=num_ext,
                num_int=num_int,
                colonia=colonia,
                cp=cp,
                estatus=estatus,
            )
            domicilio.completo = domicilio.elaborar_completo()
            domicilio.save()
            contador += 1
    console.print(f"[green]{contador} distritos alimentados.")


def alimentar_oficinas():
    """Alimentar Oficinas"""
    console = Console()
    ruta = Path(OFICINAS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando oficinas...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            oficina_id = int(row["oficina_id"])
            distrito_id = int(row["distrito_id"])
            domicilio_id = int(row["domicilio_id"])
            clave = safe_clave(row["clave"])
            descripcion = safe_string(row["descripcion"], max_len=512, save_enie=True)
            descripcion_corta = safe_string(row["descripcion_corta"], max_len=64, save_enie=True)
            es_jurisdiccional = row["es_jurisdiccional"] == "1"
            apertura = datetime.strptime(row["apertura"], "%H:%M:%S")
            cierre = datetime.strptime(row["cierre"], "%H:%M:%S")
            limite_personas = int(row["limite_personas"])
            telefono = safe_string(row["telefono"], max_len=48)
            extension = safe_string(row["extension"], max_len=24)
            estatus = row["estatus"]
            if oficina_id != contador + 1:
                console.print(f"[red]ERROR: oficina_id {oficina_id} no es consecutivo")
                sys.exit(1)
            distrito = Distrito.query.get(distrito_id)
            if distrito is None:
                console.print(f"[red]ERROR: distrito_id {distrito_id} no existe")
                sys.exit(1)
            domicilio = Domicilio.query.get(domicilio_id)
            if domicilio is None:
                console.print(f"[red]ERROR: domicilio_id {domicilio_id} no existe")
                sys.exit(1)
            Oficina(
                domicilio=domicilio,
                distrito=distrito,
                clave=clave,
                descripcion=descripcion,
                descripcion_corta=descripcion_corta,
                es_jurisdiccional=es_jurisdiccional,
                apertura=apertura,
                cierre=cierre,
                limite_personas=limite_personas,
                telefono=telefono,
                extension=extension,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} oficinas alimentadas.")


def alimentar_usuarios():
    """Alimentar Usuarios"""
    console = Console()
    ruta = Path(USUARIOS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    autoridad_nd = Autoridad.query.filter_by(clave="ND").first()
    if autoridad_nd is None:
        console.print("[red]ERROR: No se encontró la autoridad 'ND'.")
        sys.exit(1)
    oficina_nd = Oficina.query.filter_by(clave="ND").first()
    if oficina_nd is None:
        console.print("[red]ERROR: No se encontró la oficina 'ND'.")
        sys.exit(1)
    console.print("Alimentando usuarios...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            # Si usuario_id NO es consecutivo, se inserta un usuario "NO EXISTE"
            usuario_id = int(row["usuario_id"])
            while usuario_id > contador + 1:
                Usuario(
                    autoridad_id=autoridad_nd.id,
                    oficina_id=oficina_nd.id,
                    email=f"no-existe-{contador}@server.com",
                    nombres="NO EXISTE",
                    apellido_paterno="",
                    apellido_materno="",
                    curp="",
                    puesto="",
                    workspace="EXTERNO",
                    estatus="B",
                    api_key="",
                    api_key_expiracion=datetime(year=2000, month=1, day=1),
                    contrasena=pwd_context.hash(generar_contrasena()),
                ).save()
                contador += 1
            autoridad_clave = safe_clave(row["autoridad_clave"])
            oficina_id = int(row["oficina_id"])
            email = safe_email(row["email"])
            nombres = safe_string(row["nombres"], save_enie=True)
            apellido_paterno = safe_string(row["apellido_paterno"], save_enie=True)
            apellido_materno = safe_string(row["apellido_materno"], save_enie=True)
            curp = safe_string(row["curp"])
            puesto = safe_string(row["puesto"], save_enie=True)
            workspace = safe_string(row["workspace"])
            estatus = row["estatus"]
            autoridad = Autoridad.query.filter_by(clave=autoridad_clave).first()
            if autoridad is None:
                console.print(f"[red]ERROR: autoridad_clave {autoridad_clave} no existe")
                sys.exit(1)
            oficina = Oficina.query.get(oficina_id)
            if oficina is None:
                console.print(f"[red]ERROR: oficina_id {oficina_id} no existe")
                sys.exit(1)
            Usuario(
                autoridad=autoridad,
                oficina=oficina,
                email=email,
                nombres=nombres,
                apellido_paterno=apellido_paterno,
                apellido_materno=apellido_materno,
                curp=curp,
                puesto=puesto,
                workspace=workspace,
                estatus=estatus,
                api_key="",
                api_key_expiracion=datetime(year=2000, month=1, day=1),
                contrasena=pwd_context.hash(generar_contrasena()),
            ).save()
            contador += 1
    console.print(f"[green]{contador} usuarios alimentados.")


def alimentar_usuarios_roles():
    """Alimentar Usuarios-Roles"""
    console = Console()
    ruta = Path(USUARIOS_ROLES_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    usuarios_que_no_existen = []
    console.print("Alimentando usuarios-roles...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            usuario_id = int(row["usuario_id"])
            usuario = Usuario.query.get(usuario_id)
            if usuario is None:
                usuarios_que_no_existen.append(str(usuario_id))
                continue
            for rol_nombre in row["roles"].split(","):
                rol_nombre = rol_nombre.strip().upper()
                rol = Rol.query.filter_by(nombre=rol_nombre).first()
                if rol is None:
                    continue
                UsuarioRol(
                    usuario=usuario,
                    rol=rol,
                    descripcion=f"{usuario.email} en {rol.nombre}",
                ).save()
                contador += 1
    if usuarios_que_no_existen:
        console.print(f"[yellow]AVISO: {','.join(usuarios_que_no_existen)} usuarios no existen.")
    console.print(f"[green]{contador} usuarios-roles alimentados.")


def alimentar_dgt_tipos():
    """Alimentar DGT Tipos"""
    console = Console()
    ruta = Path(DGT_TIPOS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando DGT Tipos...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            clave = safe_clave(row["clave"], max_len=64)
            descripcion = safe_string(row["descripcion"], save_enie=True)
            estatus = row["estatus"]
            DgtTipo(
                clave=clave,
                descripcion=descripcion,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} DGT Tipos alimentados.")


def alimentar_dgt_depositos():
    """Alimentar DGT Depósitos"""
    console = Console()
    ruta = Path(DGT_DEPOSITOS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando DGT Depósitos...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            clave = safe_clave(row["clave"], max_len=64)
            descripcion = safe_string(row["descripcion"], save_enie=True)
            proposito = row["proposito"]
            if proposito not in DgtDepositos.PROPOSITOS:
                console.print(f"[red]ERROR: proposito {proposito} no es válido")
                sys.exit(1)
            estatus = row["estatus"]
            DgtDepositos(
                clave=clave,
                descripcion=descripcion,
                proposito=proposito,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} DGT Depósitos alimentados.")


def alimentar_dgt_rutas():
    """Alimentar DGT Rutas"""
    console = Console()
    ruta = Path(DGT_RUTAS_CSV)
    if not ruta.exists():
        console.print(f"[red]ERROR: {ruta.name} no se encontró.")
        sys.exit(1)
    if not ruta.is_file():
        console.print(f"[red]ERROR: {ruta.name} no es un archivo.")
        sys.exit(1)
    console.print("Alimentando DGT Rutas...")
    contador = 0
    with open(ruta, encoding="utf8") as puntero:
        rows = csv.DictReader(puntero)
        for row in rows:
            clave = safe_clave(row["clave"], max_len=64)
            dgt_deposito_clave = safe_clave(row["dgt_deposito_clave"], max_len=64)
            dgt_tipo_clave = safe_clave(row["dgt_tipo_clave"], max_len=64)
            autoridad_clave = safe_clave(row["autoridad_clave"])
            directorio = row["directorio"]
            estatus = row["estatus"]
            dgt_deposito = DgtDepositos.query.filter_by(clave=dgt_deposito_clave).first()
            if dgt_deposito is None:
                console.print(f"[red]ERROR: dgt_deposito_clave {dgt_deposito_clave} no existe")
                sys.exit(1)
            dgt_tipo = DgtTipo.query.filter_by(clave=dgt_tipo_clave).first()
            if dgt_tipo is None:
                console.print(f"[red]ERROR: dgt_tipo_clave {dgt_tipo_clave} no existe")
                sys.exit(1)
            DgtRuta(
                dgt_deposito=dgt_deposito,
                dgt_tipo=dgt_tipo,
                clave=clave,
                autoridad_clave=autoridad_clave,
                directorio=directorio,
                estatus=estatus,
            ).save()
            contador += 1
    console.print(f"[green]{contador} DGT Rutas alimentadas.")
def alimentar_estadistica_mercantil():
    """Alimentar el Catálogo Mercantil de Estadística desde seed/catalogo_mercantil.xlsx"""
    import re
    from pathlib import Path
    import openpyxl
    from pjecz_hercules_beta_flask.blueprints.autoridades.models import Autoridad
    from pjecz_hercules_beta_flask.blueprints.est_clases.models import EstClase
    from pjecz_hercules_beta_flask.blueprints.est_unidades.models import EstUnidad
    from pjecz_hercules_beta_flask.blueprints.est_variables.models import EstVariable
    from pjecz_hercules_beta_flask.blueprints.est_unidades_variables.models import EstUnidadVariable

    console = Console()
    # Buscar el archivo ya sea como .xlsx o con doble extension
    ruta = Path("seed/catalogo_mercantil.xlsx")
    if not ruta.exists():
        ruta = Path("seed/catalogo_mercantil.csv.xlsx")
    if not ruta.exists():
        console.print(f"[red]ERROR: No se encontró el archivo de catálogo en seed/")
        return

    console.print("Alimentando catálogo mercantil de estadística...")

    clase = EstClase.query.filter_by(clave="MERCANTIL").first()
    if not clase:
        clase = EstClase(clave="MERCANTIL", descripcion="Materia Mercantil")
        clase.save()

    autoridad = Autoridad.query.filter(Autoridad.estatus == "A").first()
    wb = openpyxl.load_workbook(ruta)
    hoja = wb.active

    def clave_limpia(t):
        return re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_").upper()[:60]

    unidad_actual = None
    u_count = 0
    v_count = 0

    for fila in hoja.iter_rows(values_only=True):
        if not fila or not any(fila):
            continue
        c0 = str(fila[0]).strip() if fila[0] else ""
        c2 = str(fila[2]).strip() if len(fila) > 2 and fila[2] else ""

        if ("Unidad de" in c0 or "Enlace Judicial" in c0) and len(c0) < 80:
            k = clave_limpia(c0)
            unidad_actual = EstUnidad.query.filter_by(clave=k).first()
            if not unidad_actual:
                unidad_actual = EstUnidad(clave=k, descripcion=c0, autoridad=autoridad, est_clase=clase)
                unidad_actual.save()
                u_count += 1

        if c2 and c2 != "Variables" and c2 != "None" and unidad_actual:
            kv = clave_limpia(c2)
            var = EstVariable.query.filter_by(clave=kv).first()
            if not var:
                var = EstVariable(clave=kv, descripcion=c2.replace("?", ""), tipo_dato="INT", unidad_medida="número")
                var.save()
                v_count += 1
            asoc = EstUnidadVariable.query.filter_by(est_unidad_id=unidad_actual.id, est_variable_id=var.id).first()
            if not asoc:
                EstUnidadVariable(est_unidad=unidad_actual, est_variable=var, obligatoria=True).save()

    console.print(f"[green]{u_count} unidades y {v_count} variables alimentadas con éxito.")

def copiar_edictos(conn_pro, cursor_pro, conn_dev, cursor_dev):
    """Copiar la tabla edictos de la BD producción (túnel SSH) a la BD local"""
    console = Console()
    # Determinar el número total de registros en la tabla edictos de la BD local
    try:
        cursor_dev.execute("SELECT COUNT(*) FROM edictos")
        total_registros = cursor_dev.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD local") from error
    # Si ya hay registros, no hacer nada
    if total_registros > 0:
        console.print(f"[yellow]AVISO: No copio edictos porque ya tiene {total_registros} registros.")
        return
    # Determinar el número total de registros en la tabla edictos de la BD producción
    try:
        cursor_pro.execute("SELECT COUNT(*) FROM edictos")
        total_registros = cursor_pro.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD producción") from error
    # Inicializar limit y offset para paginar la consulta de la BD producción
    limit = 1000
    offset = 0
    contador = 0
    # Bucle con la barra de progreso
    with Progress() as progress:
        task = progress.add_task("Copiando edictos...", total=total_registros)
        while True:
            # Leer registros en la BD producción
            try:
                cursor_pro.execute(
                    """
                        SELECT
                            autoridad_id, fecha, descripcion, expediente, numero_publicacion, archivo, url,
                            acuse_num, edicto_id_original, es_declaracion_de_ausencia, creado, modificado, estatus
                        FROM edictos
                        ORDER BY id
                        LIMIT %s OFFSET %s
                    """,
                    (limit, offset),
                )
                rows = cursor_pro.fetchall()
            except Exception as error:
                raise Exception("Error al consultar la BD producción") from error
            # Si no hay más registros, salir del ciclo
            if not rows:
                break
            # Insertar registros en la BD local
            insert_query = """
                INSERT INTO edictos
                    (autoridad_id, fecha, descripcion, expediente, numero_publicacion, archivo, url,
                    acuse_num, edicto_id_original, es_declaracion_de_ausencia, creado, modificado, estatus)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            try:
                for row in rows:
                    cursor_dev.execute(insert_query, [*row])
                    contador += 1
            except Exception as error:
                raise Exception(f"Error al insertar en la BD local: {error}") from error
            # Confirmar los cambios
            conn_dev.commit()
            # Incrementar offset para la siguiente página
            offset += limit
            # Actualizar la barra de progreso
            progress.update(task, advance=len(rows))
    console.print(f"[green]{contador} registros copiados a la tabla edictos.")


def copiar_glosas(conn_pro, cursor_pro, conn_dev, cursor_dev):
    """Copiar la tabla glosas de la BD producción (túnel SSH) a la BD local"""
    console = Console()
    # Determinar el número total de registros en la tabla glosas de la BD local
    try:
        cursor_dev.execute("SELECT COUNT(*) FROM glosas")
        total_registros = cursor_dev.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD local") from error
    # Si ya hay registros, no hacer nada
    if total_registros > 0:
        console.print(f"[yellow]AVISO: No copio glosas porque ya tiene {total_registros} registros.")
        return
    # Determinar el número total de registros en la tabla glosas de la BD producción
    try:
        cursor_pro.execute("SELECT COUNT(*) FROM glosas")
        total_registros = cursor_pro.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD producción") from error
    # Inicializar limit y offset para paginar la consulta de la BD producción
    limit = 1000
    offset = 0
    contador = 0
    # Bucle con la barra de progreso
    with Progress() as progress:
        task = progress.add_task("Copiando glosas...", total=total_registros)
        while True:
            # Leer registros en la BD producción
            try:
                cursor_pro.execute(
                    """
                        SELECT autoridad_id, fecha, tipo_juicio, descripcion, expediente, archivo, url, creado, modificado, estatus
                        FROM glosas
                        ORDER BY id
                        LIMIT %s OFFSET %s
                    """,
                    (limit, offset),
                )
                rows = cursor_pro.fetchall()
            except Exception as error:
                raise Exception("Error al consultar la BD producción") from error
            # Si no hay más registros, salir del ciclo
            if not rows:
                break
            # Insertar registros en la BD local
            insert_query = """
                INSERT INTO glosas
                    (autoridad_id, fecha, tipo_juicio, descripcion, expediente, archivo, url, creado, modificado, estatus)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            try:
                for row in rows:
                    cursor_dev.execute(insert_query, [*row])
                    contador += 1
            except Exception as error:
                raise Exception(f"Error al insertar en la BD local: {error}") from error
            # Confirmar los cambios
            conn_dev.commit()
            # Incrementar offset para la siguiente página
            offset += limit
            # Actualizar la barra de progreso
            progress.update(task, advance=len(rows))
    console.print(f"[green]{contador} registros copiados a la tabla glosas.")


def copiar_listas_de_acuerdos(conn_pro, cursor_pro, conn_dev, cursor_dev):
    """Copiar la tabla listas_de_acuerdos de la BD producción (túnel SSH) a la BD local"""
    console = Console()
    # Determinar el número total de registros en la tabla listas_de_acuerdos de la BD local
    try:
        cursor_dev.execute("SELECT COUNT(*) FROM listas_de_acuerdos")
        total_registros = cursor_dev.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD local") from error
    # Si ya hay registros, no hacer nada
    if total_registros > 0:
        console.print(f"[yellow]AVISO: No copio listas_de_acuerdos porque ya tiene {total_registros} registros.")
        return
    # Determinar el número total de registros en la tabla listas_de_acuerdos de la BD producción
    try:
        cursor_pro.execute("SELECT COUNT(*) FROM listas_de_acuerdos")
        total_registros = cursor_pro.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD producción") from error
    # Inicializar limit y offset para paginar la consulta de la BD producción
    limit = 1000
    offset = 0
    contador = 0
    # Bucle con la barra de progreso
    with Progress() as progress:
        task = progress.add_task("Copiando listas_de_acuerdos...", total=total_registros)
        while True:
            # Leer registros en la BD producción
            try:
                cursor_pro.execute(
                    """
                        SELECT autoridad_id, fecha, descripcion, archivo, url, creado, modificado, estatus
                        FROM listas_de_acuerdos
                        ORDER BY id
                        LIMIT %s OFFSET %s
                    """,
                    (limit, offset),
                )
                rows = cursor_pro.fetchall()
            except Exception as error:
                raise Exception("Error al consultar la BD producción") from error
            # Si no hay más registros, salir del ciclo
            if not rows:
                break
            # Insertar registros en la BD local
            insert_query = """
                INSERT INTO listas_de_acuerdos
                    (autoridad_id, fecha, descripcion, archivo, url, creado, modificado, estatus)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            try:
                for row in rows:
                    cursor_dev.execute(insert_query, [*row])
                    contador += 1
            except Exception as error:
                raise Exception(f"Error al insertar en la BD local: {error}") from error
            # Confirmar los cambios
            conn_dev.commit()
            # Incrementar offset para la siguiente página
            offset += limit
            # Actualizar la barra de progreso
            progress.update(task, advance=len(rows))
    console.print(f"[green]{contador} registros copiados a la tabla listas_de_acuerdos.")


def copiar_materias_tipos_juicios(conn_pro, cursor_pro, conn_dev, cursor_dev):
    """Copiar la tabla materias_tipos_juicios de la BD producción (túnel SSH) a la BD local"""
    console = Console()
    # Determinar el número total de registros en la tabla materias_tipos_juicios de la BD local
    try:
        cursor_dev.execute("SELECT COUNT(*) FROM materias_tipos_juicios")
        total_registros = cursor_dev.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD local") from error
    # Si ya hay registros, no hacer nada
    if total_registros > 0:
        console.print(f"[yellow]AVISO: No copio materias_tipos_juicios porque ya tiene {total_registros} registros.")
        return
    # Determinar el número total de registros en la tabla materias_tipos_juicios de la BD producción
    try:
        cursor_pro.execute("SELECT COUNT(*) FROM materias_tipos_juicios")
        total_registros = cursor_pro.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD producción") from error
    # Inicializar limit y offset para paginar la consulta de la BD producción
    limit = 1000
    offset = 0
    contador = 0
    # Bucle con la barra de progreso
    with Progress() as progress:
        task = progress.add_task("Copiando materias_tipos_juicios...", total=total_registros)
        while True:
            # Leer registros en la BD producción
            try:
                cursor_pro.execute(
                    """
                        SELECT materia_id, descripcion, creado, modificado, estatus
                        FROM materias_tipos_juicios
                        ORDER BY id
                        LIMIT %s OFFSET %s
                    """,
                    (limit, offset),
                )
                rows = cursor_pro.fetchall()
            except Exception as error:
                raise Exception("Error al consultar la BD producción") from error
            # Si no hay más registros, salir del ciclo
            if not rows:
                break
            # Insertar registros en la BD local
            insert_query = """
                INSERT INTO materias_tipos_juicios
                    (materia_id, descripcion, creado, modificado, estatus)
                VALUES
                    (%s, %s, %s, %s, %s)
            """
            try:
                for row in rows:
                    cursor_dev.execute(insert_query, [*row])
                    contador += 1
            except Exception as error:
                raise Exception(f"Error al insertar en la BD local: {error}") from error
            # Confirmar los cambios
            conn_dev.commit()
            # Incrementar offset para la siguiente página
            offset += limit
            # Actualizar la barra de progreso
            progress.update(task, advance=len(rows))
    console.print(f"[green]{contador} registros copiados a la tabla materias_tipos_juicios.")


def copiar_sentencias(conn_pro, cursor_pro, conn_dev, cursor_dev):
    """Copiar la tabla sentencias de la BD producción (túnel SSH) a la BD local"""
    console = Console()
    # Determinar el número total de registros en la tabla sentencias de la BD local
    try:
        cursor_dev.execute("SELECT COUNT(*) FROM sentencias")
        total_registros = cursor_dev.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD local") from error
    # Si ya hay registros, no hacer nada
    if total_registros > 0:
        console.print(f"[yellow]AVISO: No copio sentencias porque ya tiene {total_registros} registros.")
        return
    # Determinar el número total de registros en la tabla sentencias de la BD producción
    try:
        cursor_pro.execute("SELECT COUNT(*) FROM sentencias")
        total_registros = cursor_pro.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD producción") from error
    # Inicializar limit y offset para paginar la consulta de la BD producción
    limit = 1000
    offset = 0
    contador = 0
    # Bucle con la barra de progreso
    with Progress() as progress:
        task = progress.add_task("Copiando sentencias...", total=total_registros)
        while True:
            # Leer registros en la BD producción
            try:
                cursor_pro.execute(
                    """
                        SELECT
                            autoridad_id, materia_tipo_juicio_id,
                            sentencia, sentencia_fecha,
                            expediente, expediente_anio, expediente_num,
                            fecha, descripcion, es_perspectiva_genero,
                            archivo, url, creado, modificado, estatus
                        FROM sentencias
                        ORDER BY id
                        LIMIT %s OFFSET %s
                    """,
                    (limit, offset),
                )
                rows = cursor_pro.fetchall()
            except Exception as error:
                raise Exception("Error al consultar la BD producción") from error
            # Si no hay más registros, salir del ciclo
            if not rows:
                break
            # Insertar registros en la BD local
            insert_query = """
                INSERT INTO sentencias
                    (autoridad_id, materia_tipo_juicio_id,
                    sentencia, sentencia_fecha,
                    expediente, expediente_anio, expediente_num,
                    fecha, descripcion, es_perspectiva_genero,
                    archivo, url, creado, modificado, estatus)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            try:
                for row in rows:
                    cursor_dev.execute(insert_query, [*row])
                    contador += 1
            except Exception as error:
                raise Exception(f"Error al insertar en la BD local: {error}") from error
            # Confirmar los cambios
            conn_dev.commit()
            # Incrementar offset para la siguiente página
            offset += limit
            # Actualizar la barra de progreso
            progress.update(task, advance=len(rows))
    console.print(f"[green]{contador} registros copiados a la tabla sentencias.")


def copiar_vsp_digitalizaciones(conn_pro, cursor_pro, conn_dev, cursor_dev):
    """Copiar la tabla vsp_digitalizaciones de la BD producción (túnel SSH) a la BD local"""
    console = Console()
    # Determinar el número total de registros en la tabla vsp_digitalizaciones de la BD local
    try:
        cursor_dev.execute("SELECT COUNT(*) FROM vsp_digitalizaciones")
        total_registros = cursor_dev.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD local") from error
    # Si ya hay registros, no hacer nada
    if total_registros > 0:
        console.print(f"[yellow]AVISO: No copio vsp_digitalizaciones porque ya tiene {total_registros} registros.")
        return
    # Determinar el número total de registros en la tabla vsp_digitalizaciones de la BD producción
    try:
        cursor_pro.execute("SELECT COUNT(*) FROM vsp_digitalizaciones")
        total_registros = cursor_pro.fetchone()[0]
    except Exception as error:
        raise Exception("Error al contar los registros en la BD producción") from error
    # Inicializar limit y offset para paginar la consulta de la BD producción
    limit = 1000
    offset = 0
    contador = 0
    # Bucle con la barra de progreso
    with Progress() as progress:
        task = progress.add_task("Copiando vsp_digitalizaciones...", total=total_registros)
        while True:
            # Leer registros en la BD producción
            try:
                cursor_pro.execute(
                    """
                        SELECT
                            autoridad_id, expediente, expediente_anio, expediente_num,
                            descripcion, observaciones, archivo_uuid, archivo, url, tamano, tiempo, enviado,
                            creado, modificado, estatus
                        FROM vsp_digitalizaciones
                        ORDER BY id
                        LIMIT %s OFFSET %s
                    """,
                    (limit, offset),
                )
                rows = cursor_pro.fetchall()
            except Exception as error:
                raise Exception("Error al consultar la BD producción") from error
            # Si no hay más registros, salir del ciclo
            if not rows:
                break
            # Insertar registros en la BD local
            insert_query = """
                INSERT INTO vsp_digitalizaciones
                    (autoridad_id, expediente, expediente_anio, expediente_num,
                    descripcion, observaciones, archivo_uuid, archivo, url, tamano, tiempo, enviado,
                    creado, modificado, estatus)
                VALUES
                    (%s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s)
            """
            try:
                for row in rows:
                    cursor_dev.execute(insert_query, [*row])
                    contador += 1
            except Exception as error:
                raise Exception(f"Error al insertar en la BD local: {error}") from error
            # Confirmar los cambios
            conn_dev.commit()
            # Incrementar offset para la siguiente página
            offset += limit
            # Actualizar la barra de progreso
            progress.update(task, advance=len(rows))
    console.print(f"[green]{contador} registros copiados a la tabla vsp_digitalizaciones.")


def respaldar_autoridades():
    """Respaldar Autoridades"""
    console = Console()
    ruta = Path(AUTORIDADES_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {AUTORIDADES_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando autoridades...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "autoridad_id",
                "distrito_id",
                "materia_id",
                "municipio_id",
                "clave",
                "datawarehouse_id",
                "datawarehouse_id_saji",
                "descripcion",
                "descripcion_corta",
                "es_archivo_solicitante",
                "es_cemasc",
                "es_defensoria",
                "es_extinto",
                "es_jurisdiccional",
                "es_notaria",
                "es_organo_especializado",
                "es_revisor_escrituras",
                "es_vsp_digitalizaciones",
                "organo_jurisdiccional",
                "directorio_edictos",
                "directorio_glosas",
                "directorio_listas_de_acuerdos",
                "directorio_sentencias",
                "audiencia_categoria",
                "limite_dias_listas_de_acuerdos",
                "sede",
                "pagina_cabecera_url",
                "pagina_pie_url",
                "tabla_renglon_color",
                "tablero_icono",
                "destinatarios_emails",
                "con_copias_emails",
                "estatus",
            ]
        )
        for autoridad in Autoridad.query.order_by(Autoridad.id).all():
            respaldo.writerow(
                [
                    autoridad.id,
                    autoridad.distrito_id,
                    autoridad.materia_id,
                    autoridad.municipio_id,
                    autoridad.clave,
                    autoridad.datawarehouse_id,
                    autoridad.datawarehouse_id_saji,
                    autoridad.descripcion,
                    autoridad.descripcion_corta,
                    int(autoridad.es_archivo_solicitante),
                    int(autoridad.es_cemasc),
                    int(autoridad.es_defensoria),
                    int(autoridad.es_extinto),
                    int(autoridad.es_jurisdiccional),
                    int(autoridad.es_notaria),
                    int(autoridad.es_organo_especializado),
                    int(autoridad.es_revisor_escrituras),
                    int(autoridad.es_vsp_digitalizaciones),
                    autoridad.organo_jurisdiccional,
                    autoridad.directorio_edictos,
                    autoridad.directorio_glosas,
                    autoridad.directorio_listas_de_acuerdos,
                    autoridad.directorio_sentencias,
                    autoridad.audiencia_categoria,
                    autoridad.limite_dias_listas_de_acuerdos,
                    autoridad.sede,
                    autoridad.pagina_cabecera_url,
                    autoridad.pagina_pie_url,
                    autoridad.tabla_renglon_color,
                    autoridad.tablero_icono,
                    autoridad.destinatarios_emails,
                    autoridad.con_copias_emails,
                    autoridad.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} autoridades respaldadas.")


def respaldar_distritos():
    """Respaldar Distritos"""
    console = Console()
    ruta = Path(DISTRITOS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {DISTRITOS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando distritos...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "distrito_id",
                "clave",
                "nombre",
                "nombre_corto",
                "es_distrito_judicial",
                "es_distrito",
                "es_jurisdiccional",
                "estatus",
            ]
        )
        for distrito in Distrito.query.order_by(Distrito.id).all():
            respaldo.writerow(
                [
                    distrito.id,
                    distrito.clave,
                    distrito.nombre,
                    distrito.nombre_corto,
                    int(distrito.es_distrito_judicial),
                    int(distrito.es_distrito),
                    int(distrito.es_jurisdiccional),
                    distrito.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} distritos respaldados.")


def respaldar_domicilios():
    """Respaldar Domicilios"""
    console = Console()
    ruta = Path(DOMICILIOS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {DOMICILIOS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando domicilios...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "domicilio_id",
                "distrito_clave",
                "edificio",
                "estado",
                "municipio",
                "calle",
                "num_ext",
                "num_int",
                "colonia",
                "cp",
                "estatus",
            ]
        )
        for domicilio in Domicilio.query.order_by(Domicilio.id).all():
            respaldo.writerow(
                [
                    domicilio.id,
                    domicilio.distrito.clave,
                    domicilio.edificio,
                    domicilio.estado,
                    domicilio.municipio,
                    domicilio.calle,
                    domicilio.num_ext,
                    domicilio.num_int,
                    domicilio.colonia,
                    domicilio.cp,
                    domicilio.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} domicilios respaldados.")


def respaldar_estados():
    """Respaldar Estados"""
    console = Console()
    ruta = Path(ESTADOS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {ESTADOS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando estados...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "estado_id",
                "clave",
                "nombre",
                "estatus",
            ]
        )
        for estado in Estado.query.order_by(Estado.id).all():
            respaldo.writerow(
                [
                    estado.id,
                    estado.clave,
                    estado.nombre,
                    estado.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} estados respaldados.")


def respaldar_materias():
    """Respaldar Materias"""
    console = Console()
    ruta = Path(MATERIAS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {MATERIAS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando materias...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "materia_id",
                "clave",
                "nombre",
                "descripcion",
                "en_sentencias",
                "estatus",
            ]
        )
        for materia in Materia.query.order_by(Materia.id).all():
            respaldo.writerow(
                [
                    materia.id,
                    materia.clave,
                    materia.nombre,
                    materia.descripcion,
                    int(materia.en_sentencias),
                    materia.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} materias respaldadas.")


def respaldar_modulos():
    """Respaldar Modulos"""
    console = Console()
    ruta = Path(MODULOS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {MODULOS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando modulos...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "modulo_id",
                "nombre",
                "nombre_corto",
                "icono",
                "ruta",
                "en_navegacion",
                "en_plataforma_carina",
                "en_plataforma_hercules",
                "en_plataforma_hercules_beta",
                "en_plataforma_web",
                "en_portal_notarias",
                "estatus",
            ]
        )
        for modulo in Modulo.query.order_by(Modulo.id).all():
            respaldo.writerow(
                [
                    modulo.id,
                    modulo.nombre,
                    modulo.nombre_corto,
                    modulo.icono,
                    modulo.ruta,
                    int(modulo.en_navegacion),
                    int(modulo.en_plataforma_carina),
                    int(modulo.en_plataforma_hercules),
                    int(modulo.en_plataforma_hercules_beta),
                    int(modulo.en_plataforma_web),
                    int(modulo.en_portal_notarias),
                    modulo.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} modulos respaldados.")


def respaldar_municipios():
    """Respaldar Municipios"""
    console = Console()
    ruta = Path(MUNICIPIOS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {MUNICIPIOS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando municipios...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "municipio_id",
                "estado_id",
                "clave",
                "nombre",
                "estatus",
            ]
        )
        for municipio in Municipio.query.order_by(Municipio.id).all():
            respaldo.writerow(
                [
                    municipio.id,
                    municipio.estado_id,
                    municipio.clave,
                    municipio.nombre,
                    municipio.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} municipios respaldados.")


def respaldar_oficinas():
    """Respaldar Oficinas"""
    console = Console()
    ruta = Path(OFICINAS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {OFICINAS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando oficinas...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "oficina_id",
                "clave",
                "domicilio_id",
                "distrito_id",
                "descripcion",
                "descripcion_corta",
                "es_jurisdiccional",
                "apertura",
                "cierre",
                "limite_personas",
                "telefono",
                "extension",
                "estatus",
            ]
        )
        for oficina in Oficina.query.order_by(Oficina.id).all():
            respaldo.writerow(
                [
                    oficina.id,
                    oficina.clave,
                    oficina.domicilio_id,
                    oficina.distrito_id,
                    oficina.descripcion,
                    oficina.descripcion_corta,
                    int(oficina.es_jurisdiccional),
                    oficina.apertura,
                    oficina.cierre,
                    oficina.limite_personas,
                    oficina.telefono,
                    oficina.extension,
                    oficina.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} oficinas respaldadas.")


def respaldar_roles_permisos():
    """Respaldar Roles-Permisos"""
    console = Console()
    ruta = Path(ROLES_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {ROLES_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    modulos = Modulo.query.order_by(Modulo.id).all()
    console.print("Respaldando roles-permisos...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        encabezados = ["rol_id", "nombre"]
        for modulo in modulos:
            encabezados.append(modulo.nombre.lower())
        encabezados.append("estatus")
        respaldo = csv.writer(puntero)
        respaldo.writerow(encabezados)
        for rol in Rol.query.order_by(Rol.id).all():
            renglon = [rol.id, rol.nombre]
            for modulo in modulos:
                permiso_str = ""
                for permiso in rol.permisos:
                    if permiso.modulo_id == modulo.id and permiso.estatus == "A":
                        permiso_str = str(permiso.nivel)
                renglon.append(permiso_str)
            renglon.append(rol.estatus)
            respaldo.writerow(renglon)
            contador += 1
    console.print(f"[green]{contador} roles-permisos respaldados.")


def respaldar_usuarios_roles():
    """Respaldar Usuarios-Roles"""
    console = Console()
    ruta = Path(USUARIOS_ROLES_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {USUARIOS_ROLES_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando usuarios-roles...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(
            [
                "usuario_id",
                "autoridad_clave",
                "oficina_id",
                "email",
                "nombres",
                "apellido_paterno",
                "apellido_materno",
                "curp",
                "puesto",
                "roles",
                "workspace",
                "estatus",
            ]
        )
        for usuario in Usuario.query.order_by(Usuario.id).all():
            roles_list = []
            for usuario_rol in usuario.usuarios_roles:
                if usuario_rol.estatus == "A":
                    roles_list.append(usuario_rol.rol.nombre)
            respaldo.writerow(
                [
                    usuario.id,
                    usuario.autoridad.clave,
                    usuario.oficina_id,
                    usuario.email,
                    usuario.nombres,
                    usuario.apellido_paterno,
                    usuario.apellido_materno,
                    usuario.curp,
                    usuario.puesto,
                    ",".join(roles_list),
                    usuario.workspace,
                    usuario.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} usuarios-roles respaldados.")


def respaldar_dgt_tipos():
    """Respaldar DGT Tipos"""
    console = Console()
    ruta = Path(DGT_TIPOS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {DGT_TIPOS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando DGT Tipos...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(["clave", "descripcion", "estatus"])
        for dgt_tipo in DgtTipo.query.order_by(DgtTipo.clave).all():
            respaldo.writerow(
                [
                    dgt_tipo.clave,
                    dgt_tipo.descripcion,
                    dgt_tipo.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} DGT Tipos respaldados.")


def respaldar_dgt_depositos():
    """Respaldar DGT Depósitos"""
    console = Console()
    ruta = Path(DGT_DEPOSITOS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {DGT_DEPOSITOS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando DGT Depósitos...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(["clave", "descripcion", "proposito", "estatus"])
        for dgt_deposito in DgtDepositos.query.order_by(DgtDepositos.clave).all():
            respaldo.writerow(
                [
                    dgt_deposito.clave,
                    dgt_deposito.descripcion,
                    dgt_deposito.proposito,
                    dgt_deposito.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} DGT Depósitos respaldados.")


def respaldar_dgt_rutas():
    """Respaldar DGT Rutas"""
    console = Console()
    ruta = Path(DGT_RUTAS_CSV)
    if ruta.exists():
        console.print(f"[red]ERROR: {DGT_RUTAS_CSV} ya existe, no voy a sobreescribirlo.")
        sys.exit(1)
    console.print("Respaldando DGT Rutas...")
    contador = 0
    with open(ruta, "w", encoding="utf8") as puntero:
        respaldo = csv.writer(puntero)
        respaldo.writerow(["clave", "dgt_deposito_clave", "dgt_tipo_clave", "autoridad_clave", "directorio", "estatus"])
        for dgt_ruta in DgtRuta.query.order_by(DgtRuta.clave).all():
            respaldo.writerow(
                [
                    dgt_ruta.clave,
                    dgt_ruta.dgt_deposito.clave,
                    dgt_ruta.dgt_tipo.clave,
                    dgt_ruta.autoridad_clave,
                    dgt_ruta.directorio,
                    dgt_ruta.estatus,
                ]
            )
            contador += 1
    console.print(f"[green]{contador} DGT Rutas respaldadas.")


def crear_trigger_ultimo_evento(tabla_padre: str, tabla_bitacora: str, columna_fk: str):
    """Crear el trigger que copia a la tabla padre el último evento de su bitácora

    Es una función muestra: sirve de plantilla para replicar el mismo patrón (columnas
    'ultimo_evento' y 'ultimo_evento_creado' en la tabla padre, alimentadas por un
    trigger AFTER INSERT en su tabla de bitácora) en cualquier otro par tabla-bitácora.

    Los parámetros son nombres de tablas y columnas fijos en el código (no vienen de
    entradas de usuario), por lo que es seguro construir el DDL con f-strings.
    """
    console = Console()
    nombre_funcion = f"fn_{tabla_bitacora}_actualizar_ultimo_evento"
    nombre_trigger = f"trg_{tabla_bitacora}_ultimo_evento"
    database.session.execute(
        text(
            f"""
            CREATE OR REPLACE FUNCTION {nombre_funcion}()
            RETURNS TRIGGER AS $$
            BEGIN
                UPDATE {tabla_padre}
                SET ultimo_evento = NEW.evento,
                    ultimo_evento_creado = NEW.creado
                WHERE id = NEW.{columna_fk};
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;
            """
        )
    )
    database.session.execute(text(f"DROP TRIGGER IF EXISTS {nombre_trigger} ON {tabla_bitacora};"))
    database.session.execute(
        text(
            f"""
            CREATE TRIGGER {nombre_trigger}
            AFTER INSERT ON {tabla_bitacora}
            FOR EACH ROW
            EXECUTE FUNCTION {nombre_funcion}();
            """
        )
    )
    database.session.commit()
    console.print(f"[green]Trigger {nombre_trigger} creado en {tabla_bitacora}.")


@db.command()
def inicializar():
    """Inicializar la base de datos"""
    console = Console()
    if DEPLOYMENT_ENVIRONMENT != "DEVELOPMENT":
        console.print(f"[red]PROHIBIDO: No se inicializa porque DEPLOYMENT_ENVIRONMENT es {DEPLOYMENT_ENVIRONMENT}.")
        sys.exit(1)
    database.drop_all()
    database.create_all()
    crear_trigger_ultimo_evento("dgt_entregas", "dgt_entregas_bitacoras", "dgt_entrega_id")
    crear_trigger_ultimo_evento("dgt_digitalizaciones", "dgt_digitalizaciones_bitacoras", "dgt_digitalizacion_id")
    console.print("[green]La base de datos se ha inicializado correctamente.")

@db.command()
def alimentar_estadistica():
    """Alimentar el catálogo de estadística mercantil"""
    console = Console()
    if DEPLOYMENT_ENVIRONMENT == "PRODUCTION":
        console.print("[red]PROHIBIDO en producción.")
        sys.exit(1)
    alimentar_estadistica_mercantil()

@db.command()
def alimentar():
    """Alimentar la base de datos con los datos en los archivos CSV en la carpeta 'seed'"""
    console = Console()
    if DEPLOYMENT_ENVIRONMENT == "PRODUCTION":
        console.print("[red]PROHIBIDO: No se inicializa porque este es el servidor de producción.")
        sys.exit(1)
    alimentar_estados()
    alimentar_municipios()
    alimentar_materias()
    alimentar_modulos()
    alimentar_roles()
    alimentar_permisos()
    alimentar_distritos()
    alimentar_autoridades()
    alimentar_domicilios()
    alimentar_oficinas()
    alimentar_usuarios()
    alimentar_usuarios_roles()
    alimentar_dgt_tipos()
    alimentar_dgt_depositos()
    alimentar_dgt_rutas()
    alimentar_estadistica_mercantil()
    console.print("[green]La base de datos se ha alimentado correctamente.")


@db.command()
def reiniciar():
    """Reiniciar la base de datos (inicializar y alimentar)"""
    inicializar()
    alimentar()


@db.command()
def respaldar():
    """Respaldar la base de datos en archivos CSV"""
    respaldar_autoridades()
    respaldar_distritos()
    respaldar_domicilios()
    respaldar_estados()
    respaldar_materias()
    respaldar_modulos()
    respaldar_municipios()
    respaldar_oficinas()
    respaldar_roles_permisos()
    respaldar_usuarios_roles()
    respaldar_dgt_tipos()
    respaldar_dgt_depositos()
    respaldar_dgt_rutas()


@db.command()
def copiar():
    """Copiar edictos, glosas, listas de acuerdos, sentencias y vsp_digitalizaciones de la BD de producción (túnel SSH) a la BD local"""
    console = Console()
    if DEPLOYMENT_ENVIRONMENT != "DEVELOPMENT":
        console.print(f"[red]PROHIBIDO: No se inicializa porque DEPLOYMENT_ENVIRONMENT es {DEPLOYMENT_ENVIRONMENT}.")
        sys.exit(1)
    # Conectar a la BD de producción (túnel SSH)
    try:
        conn_pro = psycopg2.connect(
            dbname=PRODUCTION_DB_NAME,
            user=PRODUCTION_DB_USER,
            password=PRODUCTION_DB_PASS,
            host=PRODUCTION_DB_HOST,
            port=PRODUCTION_DB_PORT,
        )
        cursor_pro = conn_pro.cursor()
    except Exception as error:
        console.print(f"[red]Error al conectar a la BD de producción:[/red] {error}")
        return
    # Conectar a la BD local
    try:
        conn_dev = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT,
        )
        cursor_dev = conn_dev.cursor()
    except Exception as error:
        console.print(f"[red]Error al conectar a la BD local:[/red] {error}")
        return
    # Copiar tablas específicas
    try:
        copiar_edictos(conn_pro, cursor_pro, conn_dev, cursor_dev)
        copiar_materias_tipos_juicios(conn_pro, cursor_pro, conn_dev, cursor_dev)
        copiar_glosas(conn_pro, cursor_pro, conn_dev, cursor_dev)
        copiar_listas_de_acuerdos(conn_pro, cursor_pro, conn_dev, cursor_dev)
        copiar_sentencias(conn_pro, cursor_pro, conn_dev, cursor_dev)
        copiar_vsp_digitalizaciones(conn_pro, cursor_pro, conn_dev, cursor_dev)
    except Exception as error:
        console.print(f"[red]Error al copiar tablas:[/red] {error}")
    # Cerrar conexiones
    try:
        cursor_pro.close()
        conn_pro.close()
        cursor_dev.close()
        conn_dev.close()
    except Exception as error:
        console.print(f"[red]Error al cerrar conexiones:[/red] {error}")
