import random
from datetime import datetime, timedelta
import pandas as pd
from pathlib import Path

# Semilla para reproducibilidad (cámbiar o quitar para tener datos distintos cada vez)
random.seed(42)

NUM_REGISTROS = 300
FECHA_FIN = datetime.today()
FECHA_INICIO = FECHA_FIN - timedelta(days=120)

RAMOS_CONFIG = {
    "Vehicular": {
        "tipos": ["Siniestro parcial", "Robo de accesorios", "Asistencia grúa", "Daño a terceros"],
        "monto_min": 350.0,
        "monto_max": 18000.0,
        "sla_meta": 5,
    },
    "Salud": {
        "tipos": ["Reembolso consulta", "Exámenes médicos", "Emergencia clínica", "Farmacia"],
        "monto_min": 80.0,
        "monto_max": 6500.0,
        "sla_meta": 7,
    },
    "Vida": {
        "tipos": ["Consulta de cobertura", "Actualización beneficiario", "Solicitud de beneficio"],
        "monto_min": 1000.0,
        "monto_max": 50000.0,
        "sla_meta": 10,
    },
    "Hogar": {
        "tipos": ["Filtración de agua", "Corto circuito", "Cerrajero de emergencia", "Robo doméstico"],
        "monto_min": 150.0,
        "monto_max": 12000.0,
        "sla_meta": 5,
    },
}

CANALES = ["App Móvil", "Web Clientes", "Call Center", "Agencia", "Broker"]
ESTADOS = ["Cerrado", "En revisión", "Observado", "Aprobado"]
REGIONES = ["Lima", "Arequipa", "La Libertad", "Cusco", "Piura"]
ANALISTAS = ["Ana Torres", "Carlos Quispe", "Lucía Paredes", "Diego Mendoza", "Valeria Huamán"]

rango_dias = (FECHA_INICIO - FECHA_FIN).days  # negativo

filas = []
for i in range(1, NUM_REGISTROS + 1):
    ramo = random.choice(list(RAMOS_CONFIG.keys()))
    cfg = RAMOS_CONFIG[ramo]
    tipo_caso = random.choice(cfg["tipos"])
    canal = random.choices(CANALES, weights=[30, 25, 20, 15, 10], k=1)[0]
    region = random.choices(REGIONES, weights=[55, 15, 12, 10, 8], k=1)[0]
    analista = random.choice(ANALISTAS)

    dias_atras = random.randint(rango_dias, 0)
    fecha_registro = (FECHA_FIN + timedelta(days=dias_atras)).date()

    estado = random.choices(ESTADOS, weights=[45, 25, 15, 15], k=1)[0]
    dias_gestion = random.randint(1, 16) if estado != "En revisión" else random.randint(0, 12)
    fecha_cierre = (
        fecha_registro + timedelta(days=dias_gestion)
        if estado in ("Cerrado", "Aprobado")
        else None
    )

    monto_solicitado = round(random.uniform(cfg["monto_min"], cfg["monto_max"]), 2)
    factor_aprob = random.choice([1.0, 1.0, 0.85, 0.7, 0.0]) if estado == "Aprobado" else 0.0
    monto_aprobado = round(monto_solicitado * factor_aprob, 2)

    # Inyectar ~6% de registros con pequeñas imperfecciones para practicar limpieza en Power Query
    inyectar_ruido = random.random() < 0.06
    codigo_caso = f"CAS-{20260000 + i}"
    if inyectar_ruido and i % 3 == 0:
        codigo_caso = f"  {codigo_caso}  "  # espacios extra
        monto_solicitado = None  # dato faltante
    elif inyectar_ruido and i % 3 == 1:
        canal = canal.lower()  # inconsistencia de mayúsculas

    filas.append(
        {
            "id_caso": codigo_caso,
            "fecha_registro": fecha_registro,
            "fecha_cierre": fecha_cierre,
            "ramo": ramo,
            "tipo_caso": tipo_caso,
            "canal": canal,
            "region": region,
            "analista": analista,
            "estado": estado,
            "dias_gestion": dias_gestion,
            "sla_meta_dias": cfg["sla_meta"],
            "fuera_sla": "Sí" if dias_gestion > cfg["sla_meta"] else "No",
            "monto_solicitado_pen": monto_solicitado,
            "monto_aprobado_pen": monto_aprobado,
        }
    )

BASE_DIR = Path(__file__).resolve().parent.parent

carpeta_data= BASE_DIR/"data"
carpeta_data.mkdir(parents=True, exist_ok=True)

ruta_csv = carpeta_data / "casos_seguros_300.csv"
ruta_xlsx = carpeta_data / "casos_seguros_300.xlsx"

df = pd.DataFrame(filas)


df.to_csv(ruta_csv, index=False, encoding="utf-8-sig")
df.to_excel(ruta_xlsx, index=False, sheet_name="Casos")

print("Listo: se generaron 'casos_seguros_300.csv' y 'casos_seguros_300.xlsx'.")