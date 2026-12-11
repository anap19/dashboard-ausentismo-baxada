-- 1. Vista de hechos y dimensiones
CREATE VIEW v_turnos AS
SELECT h.id_turno, f.fecha, f.anio, f.mes, f.nombre_mes, f.dia_semana, f.nombre_dia_semana,
       hr.franja, p.nombre AS profesional, p.tipo AS tipo_profesional,
       pr.prestacion, pr.grupo_prestacion, fi.nombre AS financiador, fi.plan,
       e.estado, e.motivo_anulacion, e.es_ausentismo, e.cuenta_en_tasa,
       t.tipo_turno, h.es_sobreturno, h.id_paciente
FROM hechos_turnos h
JOIN dim_fecha f ON f.id_fecha = h.id_fecha
JOIN dim_hora hr ON hr.id_hora = h.id_hora
JOIN dim_profesional p ON p.id_profesional = h.id_profesional
JOIN dim_prestacion pr ON pr.id_prestacion = h.id_prestacion
JOIN dim_financiador fi ON fi.id_financiador = h.id_financiador
JOIN dim_estado e ON e.id_estado = h.id_estado
JOIN dim_tipo_turno t ON t.id_tipo_turno = h.id_tipo_turno;

-- 2. Cubo
CREATE MATERIALIZED VIEW cubo_general AS
SELECT anio, mes, nombre_mes, dia_semana, nombre_dia_semana, franja,
       grupo_prestacion, financiador, profesional, tipo_profesional, tipo_turno, es_sobreturno,
       COUNT(*) AS turnos,
       COUNT(*) FILTER (WHERE cuenta_en_tasa) AS turnos_en_tasa,
       COUNT(*) FILTER (WHERE es_ausentismo) AS ausentes
FROM v_turnos
GROUP BY anio, mes, nombre_mes, dia_semana, nombre_dia_semana, franja,
         grupo_prestacion, financiador, profesional, tipo_profesional, tipo_turno, es_sobreturno;

-- 3. Índices
CREATE INDEX indice_fechas ON hechos_turnos (id_fecha);
CREATE INDEX indice_hora ON hechos_turnos (id_hora);
CREATE INDEX indice_profesional ON hechos_turnos (id_profesional);
CREATE INDEX indice_prestacion ON hechos_turnos (id_prestacion);
CREATE INDEX indice_financiador ON hechos_turnos (id_financiador);
CREATE INDEX indice_estado ON hechos_turnos (id_estado);
CREATE INDEX indice_tipo_turno ON hechos_turnos (id_tipo_turno);
CREATE INDEX indice_paciente ON hechos_turnos (id_paciente);

-- Consultas

-- Tasa de ausentismo por mes
SELECT anio, mes, SUM(ausentes) AS ausentes, SUM(turnos_en_tasa) AS turnos_en_tasa,
       ROUND(100.0*SUM(ausentes)/NULLIF(SUM(turnos_en_tasa),0),1) AS tasa
FROM cubo_general GROUP BY anio, mes ORDER BY anio, mes;

-- por completar