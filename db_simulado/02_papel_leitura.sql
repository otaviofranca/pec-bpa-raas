-- Papel somente leitura do banco SIMULADO, no mesmo formato esperado do PEC real.
CREATE ROLE pec_leitura LOGIN PASSWORD 'leitura_simulado';
GRANT USAGE ON SCHEMA public TO pec_leitura;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO pec_leitura;
