-- Cria o banco de metadados do Airflow (usado por AIRFLOW__DATABASE__SQL_ALCHEMY_CONN).
-- Roda na inicializacao do Postgres via /docker-entrypoint-initdb.d.
CREATE DATABASE airflow;
