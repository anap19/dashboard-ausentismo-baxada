CREATE TABLE dim_fecha (
    id_fecha          INTEGER PRIMARY KEY, 
    fecha             DATE NOT NULL,
    anio              SMALLINT NOT NULL,
    mes               SMALLINT NOT NULL,
    nombre_mes        VARCHAR(15) NOT NULL,
    dia_semana        SMALLINT NOT NULL,
    nombre_dia_semana VARCHAR(15) NOT NULL
);

CREATE TABLE dim_hora (
    id_hora INTEGER PRIMARY KEY,
    hora    TIME NOT NULL,
    franja  VARCHAR(10) NOT NULL
);

CREATE TABLE dim_profesional (
    id_profesional SERIAL PRIMARY KEY,
    nombre         VARCHAR(150) NOT NULL UNIQUE,
    tipo           VARCHAR(20) NOT NULL 
);

CREATE TABLE dim_prestacion (
    id_prestacion    SERIAL PRIMARY KEY,
    prestacion       TEXT NOT NULL UNIQUE,
    grupo_prestacion VARCHAR(50) NOT NULL 
);

CREATE TABLE dim_financiador (
    id_financiador SERIAL PRIMARY KEY,
    nombre         VARCHAR(150) NOT NULL,
    codigo         VARCHAR(20) NOT NULL,        
    plan           VARCHAR(50) NOT NULL,       
    UNIQUE (nombre, codigo, plan)
);

CREATE TABLE dim_estado (
    id_estado        SERIAL PRIMARY KEY,
    estado           VARCHAR(50) NOT NULL,
    motivo_anulacion VARCHAR(100) NOT NULL,
    es_ausentismo    BOOLEAN NOT NULL,  
    cuenta_en_tasa   BOOLEAN NOT NULL,  
    UNIQUE (estado, motivo_anulacion)
);

CREATE TABLE dim_tipo_turno (
    id_tipo_turno SERIAL PRIMARY KEY,
    tipo_turno    VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE dim_paciente (
    id_paciente     SERIAL PRIMARY KEY,
    codigo_paciente VARCHAR(64) NOT NULL UNIQUE
);

CREATE TABLE hechos_turnos (
    id_turno       SERIAL PRIMARY KEY,
    id_fecha       INTEGER NOT NULL,
    id_hora        INTEGER NOT NULL,
    id_profesional INTEGER NOT NULL,
    id_prestacion  INTEGER NOT NULL,
    id_financiador INTEGER NOT NULL,
    id_estado      INTEGER NOT NULL,
    id_tipo_turno  INTEGER NOT NULL,
    id_paciente    INTEGER NOT NULL,
    es_sobreturno  BOOLEAN NOT NULL,
    FOREIGN KEY (id_fecha)       REFERENCES dim_fecha (id_fecha),
    FOREIGN KEY (id_hora)        REFERENCES dim_hora (id_hora),
    FOREIGN KEY (id_profesional) REFERENCES dim_profesional (id_profesional),
    FOREIGN KEY (id_prestacion)  REFERENCES dim_prestacion (id_prestacion),
    FOREIGN KEY (id_financiador) REFERENCES dim_financiador (id_financiador),
    FOREIGN KEY (id_estado)      REFERENCES dim_estado (id_estado),
    FOREIGN KEY (id_tipo_turno)  REFERENCES dim_tipo_turno (id_tipo_turno),
    FOREIGN KEY (id_paciente)    REFERENCES dim_paciente (id_paciente)
);