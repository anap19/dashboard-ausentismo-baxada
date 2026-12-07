"""
ETL.
Lee el excel del hospital, corrige los problemas y guarda una copia limpia en datos/turnos.csv.
"""
import unicodedata
import pandas as pd

def normalizar_col(col):
    """Nombre de columna en minúscula, sin tildes y con guión bajo"""
    col = unicodedata.normalize("NFKD", col).encode("ascii", "ignore").decode()
    return col.strip().lower().replace("/", "_").replace(" ", "_")

# Carga del excel
datos = pd.read_excel("datos/excel_practica.xlsx", dtype=str)
datos.columns = [normalizar_col(c) for c in datos.columns]

datos = datos.apply(lambda c: c.str.strip()) # saca los espacios del principio y del final de cada celda
datos = datos.replace("", float("nan")) # las celdas que quedaron vacías pasan a ser NaN

#Turnos anulados sin motivo
datos["motivo_anulacion"] = datos["motivo_anulacion"].fillna("Sin motivo")

# Filas iguales
repetida = datos["hc"].notna() & datos.duplicated() # solo se eliminan si tienen paciente
datos = datos[~repetida]
print("Filas repetidas eliminadas:", repetida.sum())

# planes escritos de forma distinta
plan = datos["plan"].str.upper().str.split().str.join(" ")
plan = plan.replace({"ÚNICO": "UNICO", "PLAN GENERAL": "GENERAL"}) # unifica ÚNICO/UNICO y PLAN GENERAL/GENERAL
datos["plan"] = plan.fillna("sin dato")

datos["profesional"] = datos["profesional_recurso"].str.upper().str.split().str.join(" ").fillna("sin dato")

# cambia el formato de la fecha del excel que viene como texto y la guarda en otra columna, a la hora también pero sin cambiar el formato
datos["fecha"] = pd.to_datetime(datos["fecha_(fecha)"], dayfirst=True)
datos["hora"] = datos["fecha_(hora)"]

# Financiador y prestación usan "-" cuando no hay dato, así que lo convierto en vacío y abajo se completa con "sin dato"
for col in ["financiador", "prestacion"]:
    datos[col] = datos[col].mask(datos[col].str.strip()=="-")
#por completar