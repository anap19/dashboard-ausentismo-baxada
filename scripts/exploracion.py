"""
Diagnóstico de calidad del excel del hospital.
Solo lee y mide, no modifica los datos.
Guarda la lista de problemas en resultados/problemas.csv
"""

import unicodedata # librería para el manejo de tildes
from pathlib import Path
import pandas as pd

# pandas muestra las tablas completas
pd.set_option("display.max_columns", None) #todas las columnas
pd.set_option("display.width", 200) # 200 caracteres
pd.set_option("display.max_rows", 200) # hasta 200 filas

ARCHIVO = "datos/excel_practica.xlsx"

# Funciones
def normalizar_col(col):
    """Nombre de columna en minúscula, sin tildes y con guion bajo"""
    col = unicodedata.normalize("NFKD", col).encode("ascii", "ignore").decode() # separa cada letra de su tilde y descarta lo que no es "ascii", o sea las tildes sueltas, decode lo convierte de vuelta en string porque encode lo dejaba como un tipo de dato "byte"
    return col.strip().lower().replace("/", "_").replace(" ", "_") # saca espacios de los extremos, pasa a minúscula y cambia / y espacios por _

def normalizar(x):
    """Valor en minúscula, sin tildes y sin espacios de más"""
    if pd.isna(x):
        return x
    x = " ".join(str(x).lower().split())
    return unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode()

def vacio(s):
    """True si la celda es NaN o tiene espacios"""
    return s.isna() | (s.str.strip() == "")

problemas = [] # por cada fila se anota la columna, el problema y la cantidad

# Carga del excel
datos = pd.read_excel(ARCHIVO, dtype=str)   # dtype=str para convertir todo a texto
datos.columns = [normalizar_col(c) for c in datos.columns]

# Fechas mal escritas
fecha = pd.to_datetime(datos["fecha_(fecha)"], errors="coerce", dayfirst=True) # uso dayfirst=True porque las fechas están en formato dia/mes/año, errors="coerce" deja la fecha vacía en lo que no puede convertir
fechas_mal = (fecha.isna() & datos["fecha_(fecha)"].notna()).sum() # guarda solo las fechas mal escritas, fecha.isna() es verdadero cuando el resultado de la conversión es vacío y datos["fecha_(fecha)"].notna() es verdadero cuando la celda original tenía algo escrito
problemas.append(("fecha_(fecha)", "Fechas que no se pueden interpretar", fechas_mal))

# Vacíos
vacios = datos.apply(vacio)   # tabla de True/False si tiene celdas vacías
print("\nVacíos por estado:")
print(vacios.groupby(datos["estado"]).sum().T) # .T hace que las columnas pasen a ser filas
estado = datos["estado"].map(normalizar)
sin_motivo = ((estado == "anulado") & vacio(datos["motivo_anulacion"])).sum()
problemas.append(("motivo_anulacion", "Turno anulado sin motivo", sin_motivo))

# Duplicados
con_pacientes = datos[~vacio(datos["hc"])]
columnas = ["hc", "profesional_recurso", "fecha_(fecha)", "fecha_(hora)"]
iguales = con_pacientes.duplicated().sum()
repetidos = con_pacientes.duplicated(subset=columnas, keep=False).sum()
problemas.append(("Fila completa", "Filas idénticas entre turnos con paciente", iguales))
problemas.append(("hc + profesional + fecha + hora", "Mismo turno repetido", repetidos))

# Variantes de escritura
print("\nVariantes de escritura")
print(datos["profesional_recurso"].value_counts(dropna=False))
print(datos["financiador"].value_counts(dropna=False))
print(datos["plan"].value_counts(dropna=False))
print(datos["estado"].value_counts(dropna=False))
print(datos["motivo_anulacion"].value_counts(dropna=False))
print(datos["st"].value_counts(dropna=False))
print(datos["tipo_de_turno"].value_counts(dropna=False))
print(datos["reprogramado"].value_counts(dropna=False))

for col in ["profesional_recurso", "financiador", "plan"]:
    conteo = datos[col].value_counts().reset_index() # se usa .reset_index() para que la columna con las variantes de escritura no funcione como indice
    conteo.columns = ["variante", "cantidad"]
    conteo["normalizado"] = conteo["variante"].map(normalizar) #se agrega una columna con cada valor normalizado
    varias = conteo.groupby("normalizado")["variante"].transform("nunique") > 1 # agrupa todas las filas por la columna normalizada y cuenta cuantas formas distintas de escribirse tiene en su grupo, da True para las que tengan mas de una forma de escribirse
    if varias.any():
        print(f"\n{col}")
        print(conteo[varias].to_string(index=False))
        problemas.append((col, "Formas distintas de escribir el mismo valor", varias.sum()))
problemas.append(("plan", "Formas distintas de escribir el mismo valor (el codigo no detecta que general y plan general son lo mismo así que lo agrego a mano)", 2))

# Inconsistencias en la recepción
sin_recepto = vacio(datos["leg._recepto"])
print("Estado frente a recepción (Falso si no tiene recepción y True si la tiene):")
print(pd.crosstab(datos["estado"], ~sin_recepto))
atendido_sin = ((estado == "atendido") & sin_recepto).sum()
anulado_con = ((estado == "anulado") & ~sin_recepto).sum()
problemas.append(("leg._recepto", "Turno atendido sin recepción", atendido_sin))
problemas.append(("leg._recepto", "Turno anulado con recepción", anulado_con))

# Lista de problemas
tabla = pd.DataFrame(problemas, columns=["columna", "problema", "cantidad"])
tabla = tabla[tabla["cantidad"] > 0]   # filtra las tuplas con cantidad 0 para que no salgan en el resultado
print(tabla.to_string(index=False))
Path("resultados").mkdir(exist_ok=True)
tabla.to_csv("resultados/problemas.csv", index=False, encoding="utf-8-sig") # index=False quita la columna de indices