# Dashboard de ausentismo de pacientes — Hospital De la Baxada

Proyecto de práctica profesional para la asignatura de Trabajo Integrador.
Solución analítica para medir y visualizar el ausentismo de pacientes.
Contiene un flujo ETL en Python, un modelo dimensional (esquema de
estrella) en PostgreSQL y un dashboard interactivo en Power BI.

## Tecnologías

- Python 3.14.3 (pandas 3.1.0) para el ETL
- PostgreSQL 18.6 como base de datos
- Power BI Desktop para el dashboard
- Git y GitHub para el control de versiones

## Estructura del repositorio

```
├── datos/      # Excel del hospital (el archivo ".gitignore" evita que se suba al repositorio)
├── scripts/    # Scripts de Python (exploración y ETL)
├── sql/        # Creación de tablas del esquema de estrella
├── docs/       # Informe
├── resultados/ # Salidas de la ejecución del archivo de exploración (excluida del repositorio)
├── .gitignore
├── requirements.txt
└── README.md
```

## Cómo ejecutarlo

1. Clonar el repositorio.
2. Crear un entorno virtual e instalar las dependencias
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
3. Colocar el Excel en la carpeta `datos/`, con el nombre "excel_practica.xlsx".
4. Ejecutar `python scripts/exploracion.py`

## Flujo de versionado

- `main` contiene la versión que funciona.
- Cada tarea se desarrolla en una rama propia con nombres cortos
  (`etl-limpieza`, `modelo-estrella`, `dashboard`).
- Cuando la tarea finaliza se integra a `main`.

## Datos y confidencialidad

Los datos provienen del sistema del Hospital De la Baxada y están
sujetos al convenio firmado, por eso no se incluyen en el repositorio.
La carpeta `datos/`, los archivos `.xlsx`, `.csv` y `.env`, y la carpeta
`resultados/` están excluidos mediante `.gitignore`.

## Estado del proyecto

Semana 3 (diseño del modelo dimensional)