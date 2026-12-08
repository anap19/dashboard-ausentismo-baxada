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
    datos[col] = datos[col].mask(datos[col]=="-") # si tiene un guion mask lo convierte en vacio

financiador = datos["financiador"].str.upper().str.split().str.join(" ")
datos["financiador_codigo"] = financiador.str.extract(r"(\d{4,6})", expand=False).fillna("sin dato") # se queda con el primer grupo de 4 a 6 digitos seguidos que encuentre, si no hay ninguno queda vacio y se completa con "sin dato", expand=False hace que devuelva una columna y no una tabla
datos["financiador_nombre"] = financiador.str.split(r"\d{4,6}", n=1).str[0].str.strip(" -").fillna("sin dato") # corta el texto donde empieza el codigo, n=1 es para cortar solo una vez, str[0] para quedarse con lo que esta antes del codigo, y strip saca los espacios y guiones que queden de por medio

# prestaciones con varias lineas
p = datos["prestacion"].str.replace("\n", " / ") # si hay varias prestaciones en una celda quedan separadas por " / "
p = p.str.upper().str.split().str.join(" ")
p = p.str.removeprefix("1.").str.strip() # saca la numeración "1."
p = p.fillna("sin dato")
datos["prestacion"] = p

# Palabras para agrupar prestaciones
grupos_prestacion = [("EXTRAC", "Extracción de sangre"),
                     ("CONSULTA", "Consulta médica"),
                     ("TOMOGRAF", "Tomografía"),
                     ("RADIOGRAF", "Radiografía"),
                     ("E.C.G", "Cardiología"),
                     ("ERGOMETRIA", "Cardiología"),
                     ("HOLTER", "Cardiología"),
                     ("M.A.P.A", "Cardiología"),
                     ("ECOCARDIOGRAMA", "Cardiología"),
                     ("CARDIACO", "Cardiología"),
                     ("DOPPLER", "Ecodoppler"),
                     ("ECOGRAF", "Ecografía"),
                     ("KINESIC", "Kinesiología"),
                     ("RECETA", "Recetas"),
                     ("VACUNA", "Vacunas e inyectables"),
                     ("INYECTABLE", "Vacunas e inyectables"),
                     ("PREQUIR", "Control pre y postquirúrgico"),
                     ("POSTQUIR", "Control pre y postquirúrgico"),
                     ("ELECTROENCEFALOGRAMA", "Neurofisiología"),
                     ("AUDIOMETRIA", "Audiometría"),
                     ("ESPIROMETR", "Espirometría"),
                     ("SIGNOS VITALES", "Controles de enfermería"),
                     ("TENSI", "Controles de enfermería"),
                     ("CITOLOGIA", "Ginecología y obstetricia"),
                     ("EMBARAZO", "Ginecología y obstetricia")]

def agrupar(prestacion):
    if prestacion == "sin dato":
        return "sin dato"
    for palabra, grupo in grupos_prestacion:
        if palabra in prestacion:
            return grupo
    return "Otras"

datos["grupo_prestacion"] = datos["prestacion"].map(agrupar) # se aplica la funcion para todas las filas de la columna prestacion y se guarda en grupo_prestacion

columnas= ["hc","fecha","hora","profesional","prestacion","grupo_prestacion","financiador_nombre","financiador_codigo","plan","estado","motivo_anulacion","tipo_de_turno","st"]
datos[columnas].to_csv("datos/turnos.csv", index=False, encoding="utf-8-sig")
print("Filas guardadas:", len(datos))