import hmac
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()
CLAVE = os.getenv("CLAVE_PACIENTE")
if not CLAVE:
    raise SystemExit("Falta CLAVE_PACIENTE en el archivo .env")

MESES = {1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio",
         7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"}
DIAS = {1: "lunes", 2: "martes", 3: "miércoles", 4: "jueves", 5: "viernes", 6: "sábado", 7: "domingo"}

datos = pd.read_csv("datos/turnos.csv", dtype=str)

# dim_fecha
fecha = pd.to_datetime(datos["fecha"])
datos["id_fecha"] = fecha.dt.strftime("%Y%m%d").astype(int)
dim_fecha = pd.DataFrame({"fecha": fecha.drop_duplicates().sort_values()})
dim_fecha["id_fecha"] = dim_fecha["fecha"].dt.strftime("%Y%m%d").astype(int)
dim_fecha["anio"] = dim_fecha["fecha"].dt.year
dim_fecha["mes"] = dim_fecha["fecha"].dt.month
dim_fecha["nombre_mes"] = dim_fecha["mes"].map(MESES)
dim_fecha["dia_semana"] = dim_fecha["fecha"].dt.dayofweek + 1
dim_fecha["nombre_dia_semana"] = dim_fecha["dia_semana"].map(DIAS)
dim_fecha["fecha"] = dim_fecha["fecha"].dt.date

# dim_hora
hora = pd.to_datetime(datos["hora"], format="%H:%M:%S")
datos["id_hora"] = hora.dt.hour * 100 + hora.dt.minute
dim_hora = pd.DataFrame({"id_hora": datos["id_hora"], "hora": hora.dt.time}).drop_duplicates("id_hora")
dim_hora["franja"] = (dim_hora["id_hora"] < 1200).map({True: "mañana", False: "tarde"})

# dim_profesional
dim_profesional = datos[["profesional"]].drop_duplicates().rename(columns={"profesional": "nombre"}).reset_index(drop=True) #drop_duplicates() deja una fila por cada valor distinto y reset_index(drop=True) vuelve a numerar cada fila
dim_profesional.insert(0, "id_profesional", dim_profesional.index + 1)
dim_profesional["tipo"] = "servicio o equipo"
dim_profesional.loc[dim_profesional["nombre"].str.contains(",", regex=False), "tipo"] = "persona"
dim_profesional.loc[dim_profesional["nombre"] == "sin dato", "tipo"] = "sin dato"

# dim_prestacion
dim_prestacion = datos[["prestacion", "grupo_prestacion"]].drop_duplicates().reset_index(drop=True)
dim_prestacion.insert(0, "id_prestacion", dim_prestacion.index + 1)

# dim_financiador
dim_financiador = datos[["financiador_nombre", "financiador_codigo", "plan"]].drop_duplicates().reset_index(drop=True)
dim_financiador.columns = ["nombre", "codigo", "plan"]
dim_financiador.insert(0, "id_financiador", dim_financiador.index + 1)

# dim_tipo_turno
dim_tipo_turno = datos[["tipo_de_turno"]].drop_duplicates().rename(columns={"tipo_de_turno": "tipo_turno"}).reset_index(drop=True)
dim_tipo_turno.insert(0, "id_tipo_turno", dim_tipo_turno.index + 1)

# dim_estado
dim_estado = datos[["estado", "motivo_anulacion"]].drop_duplicates().reset_index(drop=True)
dim_estado.insert(0, "id_estado", dim_estado.index + 1)
dim_estado["es_ausentismo"] = dim_estado["estado"].isin(["Ausente"])
dim_estado["cuenta_en_tasa"] = dim_estado["estado"].isin(["Atendido", "Ausente"])

# dim_paciente
dim_paciente = pd.DataFrame({"hc": datos["hc"].dropna().drop_duplicates()}).reset_index(drop=True)
dim_paciente.insert(0, "id_paciente", dim_paciente.index + 1)
dim_paciente["codigo_paciente"] = dim_paciente["hc"].map(lambda hc: hmac.new(CLAVE.encode(), hc.encode(), "sha256").hexdigest()[:16])
id_por_hc = dict(zip(dim_paciente["hc"], dim_paciente["id_paciente"]))
dim_paciente = dim_paciente.drop(columns="hc")
sin_paciente = pd.DataFrame({"id_paciente": [0], "codigo_paciente": ["SIN PACIENTE"]})
dim_paciente = pd.concat([sin_paciente, dim_paciente], ignore_index=True)
datos["id_paciente"] = datos["hc"].map(id_por_hc).fillna(0).astype(int)

# Tabla de hechos
hechos = datos.merge(dim_profesional[["id_profesional", "nombre"]], left_on="profesional", right_on="nombre", how="left").drop(columns="nombre")
hechos = hechos.merge(dim_prestacion[["id_prestacion", "prestacion"]], on="prestacion", how="left")
hechos = hechos.merge(dim_financiador, left_on=["financiador_nombre", "financiador_codigo", "plan"],
                      right_on=["nombre", "codigo", "plan"], how="left").drop(columns=["nombre", "codigo"])
hechos = hechos.merge(dim_estado[["id_estado", "estado", "motivo_anulacion"]], on=["estado", "motivo_anulacion"], how="left")
hechos = hechos.merge(dim_tipo_turno, left_on="tipo_de_turno", right_on="tipo_turno", how="left")
hechos["es_sobreturno"] = hechos["st"] == "S"
hechos = hechos[["id_fecha", "id_hora", "id_profesional", "id_prestacion", "id_financiador",
                 "id_estado", "id_tipo_turno", "id_paciente", "es_sobreturno"]]

# Carga a PostgreSQL
url = URL.create("postgresql+psycopg2", username=os.getenv("DB_USER"), password=os.getenv("DB_PASSWORD"),
                 host=os.getenv("DB_HOST"), port=os.getenv("DB_PORT"), database=os.getenv("DB_NAME"))
engine = create_engine(url)

with engine.begin() as con: # la conexión funciona como una transacción, si da error se deshace todo
    con.execute(text("TRUNCATE hechos_turnos, dim_fecha, dim_hora, dim_profesional, dim_prestacion, "
                     "dim_financiador, dim_estado, dim_tipo_turno, dim_paciente RESTART IDENTITY")) # se vacía todo porque si se ejecuta más de una vez (porque se actualizó el excel por ej.) los turnos se duplicarían
    dim_fecha.to_sql("dim_fecha", con, if_exists="append", index=False) # index=False elimina la columna del índice de pandas
    dim_hora.to_sql("dim_hora", con, if_exists="append", index=False)
    dim_profesional.to_sql("dim_profesional", con, if_exists="append", index=False)
    dim_prestacion.to_sql("dim_prestacion", con, if_exists="append", index=False)
    dim_financiador.to_sql("dim_financiador", con, if_exists="append", index=False)
    dim_estado.to_sql("dim_estado", con, if_exists="append", index=False)
    dim_tipo_turno.to_sql("dim_tipo_turno", con, if_exists="append", index=False)
    dim_paciente.to_sql("dim_paciente", con, if_exists="append", index=False)
    hechos.to_sql("hechos_turnos", con, if_exists="append", index=False, method="multi", chunksize=5000) # method="multi" agrega varias filas por cada insert en vez de una por una y chunksize=5000 limita la cantidad a 5000 filas
print("\nCarga terminada")

# Validación (para comparar los valores con los del excel)
with engine.connect() as con:
    total = con.execute(text("SELECT COUNT(*) FROM hechos_turnos")).scalar()
    sin_pac = con.execute(text("SELECT COUNT(*) FROM hechos_turnos WHERE id_paciente = 0")).scalar()
    por_estado = pd.read_sql(text("SELECT e.estado, COUNT(*) AS turnos FROM hechos_turnos h "
                                  "JOIN dim_estado e ON e.id_estado = h.id_estado GROUP BY e.estado"), con)
    tasa_base = con.execute(text("SELECT 100.0 * COUNT(*) FILTER (WHERE e.es_ausentismo) / "
                                 "NULLIF(COUNT(*) FILTER (WHERE e.cuenta_en_tasa), 0) " #NULLIF convierte 0 en NULL para que las divisiones por cero devuelvan vacío y no error
                                 "FROM hechos_turnos h JOIN dim_estado e ON e.id_estado = h.id_estado")).scalar()

tasa_csv = 100 * datos["estado"].isin(["Ausente"]).sum() / datos["estado"].isin(["Ausente", "Atendido"]).sum()
controles = [("Total de turnos", len(datos), total),
             ("Turnos sin paciente", int(datos["hc"].isna().sum()), sin_pac),
             ("Turnos por estado", datos["estado"].value_counts().to_dict(), dict(zip(por_estado["estado"], por_estado["turnos"]))),
             ("Tasa de ausentismo (%)", round(float(tasa_csv), 1), round(float(tasa_base), 1))]
print("\nValidación:")
for nombre, esperado, obtenido in controles:
    print("  OK   " if esperado == obtenido else "  ERROR", nombre, "| esperado:", esperado, "| en la base:", obtenido)