-- Fixture dos testes das consultas RC01-RC09 (banco hypedb_test).
-- Dados mínimos e determinísticos, com ids fixos (OVERRIDING SYSTEM VALUE) para que os
-- resultados esperados dos testes possam ser calculados à mão. As sequences são alinhadas
-- depois pelo base.py. Cada bloco comenta o cenário que cobre. Este fixture NÃO substitui
-- o seed do back (backend/app/scripts/seed.py).

-- =====================================================================
-- Referências: cargos, papéis, setores
-- =====================================================================
-- 'Diretor' precisa ser o cargo 1: o índice uq_ocupa_diretor_ativo do schema depende disso.
-- Segue o que o Hype confirmou sobre a lista diretor, supervisor, membro, professor tutor,
-- participante, participanteAEX, palestrante e patrocinador:
--   cargos (de membros, num setor): Diretor, Supervisor, Membro;
--   papéis (numa participação): Participante (assiste aos cursos da AEX, é o público do RC09),
--     ParticipanteAEX (constrói a AEX, é a equipe e o RC09 a ignora), Palestrante (em eventos) e,
--     na participação de um projeto, Membro (faz as atividades), Diretor (planeja) e Supervisor
--     (supervisiona). Esses três são cargo e papel ao mesmo tempo;
--   Professor Tutor é um colaborador (tipo de vínculo) e Patrocinador é um parceiro: nenhum dos
--     dois é papel nem cargo.
-- No fixture, Participante também cobre presença em eventos e reuniões, para os quais a lista do
-- Hype não traz um papel próprio. Organizador vem dos exemplos do PDF e existe só aqui, para ter
-- mais de um papel por atividade.
INSERT INTO cargo (id_cargo, nome) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Diretor'),
    (2, 'Supervisor'),
    (3, 'Membro');

INSERT INTO papel (id_papel, nome, descricao) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Participante',    'Assiste aos cursos da AEX (e, no fixture, a eventos e reuniões)'),
    (2, 'ParticipanteAEX', 'Constrói a AEX (equipe)'),
    (3, 'Organizador',     'Organiza a atividade (exemplo do PDF, só no fixture)'),
    (4, 'Palestrante',     'Palestra em eventos'),
    (5, 'Diretor',         'Planeja o projeto'),
    (6, 'Supervisor',      'Supervisiona o projeto'),
    (7, 'Membro',          'Faz as atividades do projeto');

INSERT INTO setor (id_setor, nome, descricao) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Marketing', 'Divulgação e redes sociais'),
    (2, 'Projetos',  'Área de Estudos e projetos');

-- =====================================================================
-- Pessoas
--   1 Ana        membro, Diretora de Marketing desde 2026-04-01 (antes Supervisora)
--   2 Bruno      membro, foi Diretor de Marketing até 2026-03-31 (troca de diretor)
--   3 Carla      membro, Diretora de Projetos
--   4 Diego      membro, Supervisor de Projetos
--   5 Elisa      membro SEM nenhuma participação (aparece nos rankings de quem menos participou)
--   6 Fabio      ex-membro (saiu em 2026-02-28)
--   7 Gabriela   membro E colaboradora ao mesmo tempo
--   8 Helena     colaboradora pura (professora)
--   9 Igor, 10 Julia, 11 Kaique  externos (não são membros nem colaboradores)
-- =====================================================================
INSERT INTO pessoa (id_pessoa, nome, email, escolaridade, instituicao, cidade) OVERRIDING SYSTEM VALUE VALUES
    (1,  'Ana Souza',      'ana@exemplo.test',      'Graduação',     'USP EACH',          'São Paulo'),
    (2,  'Bruno Lima',     'bruno@exemplo.test',    'Graduação',     'USP EACH',          'São Paulo'),
    (3,  'Carla Mendes',   'carla@exemplo.test',    'Graduação',     'USP EACH',          'Guarulhos'),
    (4,  'Diego Alves',    'diego@exemplo.test',    'Graduação',     'USP EACH',          'São Paulo'),
    (5,  'Elisa Prado',    'elisa@exemplo.test',    'Graduação',     'USP EACH',          'Osasco'),
    (6,  'Fabio Rocha',    'fabio@exemplo.test',    'Graduação',     'USP EACH',          'São Paulo'),
    (7,  'Gabriela Nunes', 'gabriela@exemplo.test', 'Mestrado',      'USP',               'São Paulo'),
    (8,  'Helena Costa',   'helena@exemplo.test',   'Doutorado',     'USP EACH',          'São Paulo'),
    (9,  'Igor Teixeira',  'igor@exemplo.test',     'Graduação',     'Universidade Alfa', 'Santo André'),
    (10, 'Julia Ramos',    'julia@exemplo.test',    'Ensino Médio',  'Escola Beta',       'São Paulo'),
    (11, 'Kaique Dias',    'kaique@exemplo.test',   'Graduação',     'Universidade Gama', 'Barueri');

INSERT INTO membro (id_pessoa, nusp, curso_graduacao, ano_ingresso_graduacao, nivel_formacao,
                    data_entrada, data_saida, motivo_saida, status) VALUES
    (1, '10000001', 'Sistemas de Informação', 2024, 'Graduação', '2025-02-10', NULL,         NULL,        'ativo'),
    (2, '10000002', 'Sistemas de Informação', 2024, 'Graduação', '2025-02-10', NULL,         NULL,        'ativo'),
    (3, '10000003', 'Ciências de Dados',      2023, 'Graduação', '2025-02-10', NULL,         NULL,        'ativo'),
    (4, '10000004', 'Ciências de Dados',      2025, 'Graduação', '2025-05-15', NULL,         NULL,        'ativo'),
    (5, '10000005', 'Sistemas de Informação', 2025, 'Graduação', '2025-08-01', NULL,         NULL,        'ativo'),
    (6, '10000006', 'Sistemas de Informação', 2021, 'Graduação', '2024-08-01', '2026-02-28', 'Formatura', 'ex-membro'),
    (7, '10000007', 'Ciências de Dados',      2022, 'Mestrado',  '2025-09-01', NULL,         NULL,        'ativo');

INSERT INTO colaborador (id_pessoa, tipo_vinculo, organizacao, link_lattes_linkedin) VALUES
    (7, 'Palestrante',     'Instituto X', 'https://linkedin.exemplo.test/gabriela'),
    (8, 'Professor Tutor', 'USP EACH',    'https://lattes.exemplo.test/helena');

-- =====================================================================
-- Cargos por setor, com histórico (RN01). Cada setor tem um Diretor ativo (data_fim nula).
-- Marketing trocou de diretor em 2026-04-01: Bruno -> Ana.
-- =====================================================================
INSERT INTO ocupa (id_membro, id_setor, id_cargo, data_inicio, data_fim) VALUES
    (2, 1, 1, '2025-03-01', '2026-03-31'),  -- Bruno: Diretor de Marketing (encerrado)
    (2, 1, 2, '2026-04-01', NULL),          -- Bruno: passa a Supervisor de Marketing
    (1, 1, 2, '2025-03-01', '2026-03-31'),  -- Ana: Supervisora de Marketing (encerrado)
    (1, 1, 1, '2026-04-01', NULL),          -- Ana: Diretora de Marketing (ativo)
    (3, 2, 1, '2025-03-01', NULL),          -- Carla: Diretora de Projetos (ativo)
    (4, 2, 2, '2025-06-01', NULL),          -- Diego: Supervisor de Projetos (ativo)
    (6, 2, 2, '2025-03-01', '2026-02-28'),  -- Fabio: Supervisor de Projetos até sair
    (5, 1, 3, '2025-08-01', NULL),          -- Elisa: Membro de Marketing
    (7, 2, 3, '2025-09-01', NULL);          -- Gabriela: Membro de Projetos

-- =====================================================================
-- Atividades dos 5 subtipos (RN03): cada linha de atividade tem a linha da subclasse
-- =====================================================================
INSERT INTO chamada_ae (id_chamada, periodo, data_inicio, data_fim) OVERRIDING SYSTEM VALUE VALUES
    (1, '2026.1', '2026-02-01', '2026-02-28');

INSERT INTO atividade_extensao (id_ae, nome, sigla) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Introdução a Python',              'IPY'),
    (2, 'Estatística para Ciência de Dados', 'ECD');

INSERT INTO atividade (id_atividade, subtipo, nome, descricao, data_inicio, data_fim, status) OVERRIDING SYSTEM VALUE VALUES
    (1,  'EVENTO',           'Workshop de Machine Learning',            'Workshop prático',            '2026-03-14', '2026-03-14', 'concluida'),
    (2,  'EVENTO',           'Palestra de Ciência de Dados',            'Palestra aberta',             '2026-05-20', '2026-05-20', 'concluida'),
    (3,  'EVENTO',           'Hackathon Hype',                          'Maratona de projetos',        '2026-09-12', '2026-09-13', 'concluida'),
    (4,  'EVENTO',           'Meetup de IA',                            'Encontro da comunidade',      '2026-12-05', NULL,         'planejada'),
    (5,  'REUNIAO',          'Reunião Geral de Março',                  'Reunião geral (sem setor)',   '2026-03-02', '2026-03-02', 'concluida'),
    (6,  'REUNIAO',          'Reunião de Marketing',                    'Reunião do setor',            '2026-04-08', '2026-04-08', 'concluida'),
    (7,  'ATIVIDADE_SETOR',  'Campanha de divulgação do Workshop',      'Atividade do setor',          '2026-02-20', '2026-03-13', 'concluida'),
    (8,  'PROJETO',          'Projeto de Previsão de Evasão',           'Projeto da Área de Estudos',  '2026-03-01', '2026-08-31', 'concluida'),
    (9,  'OFERECIMENTO_AEX', 'Introdução a Python 2026.1',              'Oferecimento da AEX IPY',     '2026-04-06', '2026-06-15', 'concluida'),
    (10, 'OFERECIMENTO_AEX', 'Estatística para Ciência de Dados 2026.2', 'Oferecimento da AEX ECD',    '2026-09-07', '2026-11-16', 'concluida');

INSERT INTO evento (id_atividade, tipo_evento, capacidade) VALUES
    (1, 'workshop',  60),
    (2, 'palestra',  100),
    (3, 'hackathon', 40),
    (4, 'meetup',    80);

INSERT INTO reuniao (id_atividade, pauta, link_ata, id_setor) VALUES
    (5, 'Planejamento do semestre', NULL, NULL),  -- reunião geral: sem setor
    (6, 'Calendário de posts',      NULL, 1);     -- reunião do setor Marketing

INSERT INTO atividade_setor (id_atividade, tipo, id_setor) VALUES
    (7, 'campanha', 1);

INSERT INTO projeto_area_estudos (id_atividade, min_membros, max_membros, id_chamada) VALUES
    (8, 3, 6, 1);

INSERT INTO projeto_tipo (id_atividade, tipo) VALUES
    (8, 'pratico');

INSERT INTO oferecimento_aex (id_atividade, periodo, vagas, carga_horaria, id_ae) VALUES
    (9,  '2026.1', 30, 40, 1),
    (10, '2026.2', 25, 40, 2);

-- =====================================================================
-- Participações base (blocos seguintes acrescentam as suas, com ids distintos)
--   Evento 1: membros, um externo (Igor) e uma colaboradora pura (Helena)
--   Evento 2: um externo (Julia), Gabriela (membro e colaboradora) e uma participação cancelada
--   Reunião Geral (5): presença registrada, inclusive uma ausência
-- RN04: pessoas que não são membros só aparecem em EVENTO ou OFERECIMENTO_AEX.
-- =====================================================================
INSERT INTO participacao (id_participacao, id_pessoa, id_atividade, id_papel, data_inscricao,
                          status, presente, horas, frequencia, concluiu) OVERRIDING SYSTEM VALUE VALUES
    (1,  1,  1, 1, '2026-03-01', 'concluido',  true,  4, 100, true),   -- Ana, Participante
    (2,  2,  1, 3, '2026-03-01', 'concluido',  true,  6, 100, true),   -- Bruno, Organizador
    (3,  3,  1, 1, '2026-03-02', 'concluido',  true,  4, 100, true),   -- Carla, Participante
    (4,  9,  1, 1, '2026-03-05', 'concluido',  true,  4, 100, true),   -- Igor (externo)
    (5,  8,  1, 4, '2026-03-01', 'concluido',  true,  3, 100, true),   -- Helena (colaboradora), Palestrante
    (6,  1,  2, 1, '2026-05-10', 'concluido',  true,  2, 100, true),   -- Ana
    (7,  10, 2, 1, '2026-05-11', 'concluido',  true,  2, 100, true),   -- Julia (externa)
    (8,  7,  2, 4, '2026-05-01', 'concluido',  true,  2, 100, true),   -- Gabriela, Palestrante
    (9,  3,  2, 1, '2026-05-12', 'cancelado',  false, 0, 0,   false),  -- Carla: inscrição cancelada
    (10, 1,  5, 1, '2026-03-02', 'concluido',  true,  1, 100, NULL),   -- Reunião Geral: Ana presente
    (11, 2,  5, 1, '2026-03-02', 'concluido',  true,  1, 100, NULL),   -- Bruno presente
    (12, 3,  5, 1, '2026-03-02', 'concluido',  true,  1, 100, NULL),   -- Carla presente
    (13, 4,  5, 1, '2026-03-02', 'confirmado', false, 0, 0,   NULL);   -- Diego ausente

-- =====================================================================
-- Bloco RC09 (impacto da extensão)
--   Oferecimento 9  (IPY 2026.1): 9 feedbacks, 8 com nota (10 8 7 6 5 4 2 1) e 1 sem nota.
--       Participante (quem assiste): 5 inscritos (3 externos e 2 membros), sendo 1 desistente;
--       mais 1 inscrição cancelada (fora das contas). 3 concluintes. Palestrante e
--       ParticipanteAEX (a equipe que constrói a AEX) não entram nas contas, porque o papel é
--       outro. O Diego é público (não concluiu) e também equipe (linha 113, concluída): conta
--       uma vez e não conta como concluinte. A Gabriela só é equipe e não vira participante.
--   Oferecimento 10 (ECD 2026.2): sem feedback; 4 inscritos (1 desistente), 2 concluintes.
--   Oferecimento 11 (IPY 2026.2): planejado, sem feedback e sem participantes.
-- Ids de participação deste bloco começam em 101. Elisa (5) nunca recebe participação.
-- =====================================================================
INSERT INTO atividade (id_atividade, subtipo, nome, descricao, data_inicio, data_fim, status) OVERRIDING SYSTEM VALUE VALUES
    (11, 'OFERECIMENTO_AEX', 'Introdução a Python 2026.2', 'Oferecimento planejado da AEX IPY', '2026-12-07', '2027-02-15', 'planejada');

INSERT INTO oferecimento_aex (id_atividade, periodo, vagas, carga_horaria, id_ae) VALUES
    (11, '2026.2', 30, 40, 1);

-- Notas nos limites das faixas: 7 (positivo), 6 e 5 (neutro), 4 (negativo). O feedback 9 não tem nota.
INSERT INTO feedback (id_feedback, id_atividade, data, nota, comentario, origem) OVERRIDING SYSTEM VALUE VALUES
    (1, 9, '2026-06-16', 10,   'Excelente',          'formulario'),
    (2, 9, '2026-06-16', 8,    'Muito bom',          'formulario'),
    (3, 9, '2026-06-17', 7,    'Bom',                'formulario'),
    (4, 9, '2026-06-17', 6,    'Razoável',           'formulario'),
    (5, 9, '2026-06-18', 5,    'Regular',            'formulario'),
    (6, 9, '2026-06-18', 4,    'Abaixo do esperado', 'formulario'),
    (7, 9, '2026-06-19', 2,    'Ruim',               'formulario'),
    (8, 9, '2026-06-19', 1,    'Muito ruim',         'formulario'),
    (9, 9, '2026-06-20', NULL, 'Sem nota',           'formulario');

INSERT INTO participacao (id_participacao, id_pessoa, id_atividade, id_papel, data_inscricao,
                          status, presente, horas, frequencia, concluiu) OVERRIDING SYSTEM VALUE VALUES
    -- Oferecimento 9 (papel 1, Participante: quem assiste ao curso)
    (101, 9,  9, 1, '2026-03-20', 'concluido',  true,  40, 95,  true),   -- Igor (externo), concluiu
    (102, 10, 9, 1, '2026-03-21', 'concluido',  true,  40, 100, true),   -- Julia (externa), concluiu
    (103, 11, 9, 1, '2026-03-22', 'desistente', true,  8,  20,  false),  -- Kaique (externo), desistiu
    (104, 2,  9, 1, '2026-03-22', 'concluido',  true,  40, 100, true),   -- Bruno (membro), concluiu
    (105, 4,  9, 1, '2026-03-23', 'confirmado', true,  24, 60,  false),  -- Diego (membro), não concluiu
    (106, 3,  9, 1, '2026-03-23', 'cancelado',  false, 0,  0,   false),  -- Carla: inscrição cancelada
    (108, 7,  9, 4, '2026-03-15', 'concluido',  true,  2,  100, true),   -- Gabriela, Palestrante
    (113, 4,  9, 2, '2026-03-10', 'concluido',  true,  20, 100, true),   -- Diego, ParticipanteAEX (equipe)
    (114, 7,  9, 2, '2026-03-10', 'concluido',  true,  16, 100, true),   -- Gabriela, ParticipanteAEX (equipe)
    -- Oferecimento 10 (papel 1, Participante)
    (109, 10, 10, 1, '2026-08-20', 'confirmado', true,  0,  0,   NULL),  -- Julia (externa), em andamento
    (110, 11, 10, 1, '2026-08-21', 'concluido',  true,  40, 100, true),  -- Kaique (externo), concluiu
    (111, 1,  10, 1, '2026-08-21', 'concluido',  true,  40, 100, true),  -- Ana (membro), concluiu
    (112, 9,  10, 1, '2026-08-22', 'desistente', false, 4,  10,  false); -- Igor (externo), desistiu

-- =====================================================================
-- Bloco RC08 (redes sociais): 8 posts nas redes do Hype (youtube, instagram, linkedin)
--   Caixas diferentes de propósito (Instagram e instagram) para testar a normalização.
--   Post 2 divulga duas atividades (1 e 7): entra nas duas em por_atividade e conta uma vez em por_rede.
--   Post 6 tem métricas zeradas, post 7 não tem data de publicação, post 8 não divulga atividade.
-- engajamento = curtidas + comentários + compartilhamentos
--   post:  1     2    3     4    5     6   7    8
--   rede:  Ins   ins  YT    LI   yt    Ins ins  li
--   views: 1000  500  2000  300  4000  0   100  600
--   eng:   115   60   110   35   260   0   12   70
-- =====================================================================
INSERT INTO post (id_post, url, rede, data_publicacao, atualizado_em, visualizacoes, curtidas,
                  comentarios, compartilhamentos) OVERRIDING SYSTEM VALUE VALUES
    (1, 'https://instagram.exemplo.test/p1', 'Instagram', '2026-03-01', '2026-06-01 10:00:00+00', 1000, 100, 10, 5),
    (2, 'https://instagram.exemplo.test/p2', 'instagram', '2026-03-10', '2026-06-01 10:00:00+00', 500,  50,  5,  5),
    (3, 'https://youtube.exemplo.test/p3',   'YouTube',   '2026-03-12', '2026-06-01 10:00:00+00', 2000, 80,  20, 10),
    (4, 'https://linkedin.exemplo.test/p4',  'LinkedIn',  '2026-04-02', '2026-06-01 10:00:00+00', 300,  30,  3,  2),
    (5, 'https://youtube.exemplo.test/p5',   'youtube',   '2026-05-15', '2026-06-01 10:00:00+00', 4000, 200, 40, 20),
    (6, 'https://instagram.exemplo.test/p6', 'Instagram', '2026-05-18', '2026-06-01 10:00:00+00', 0,    0,   0,  0),
    (7, NULL,                                'instagram', NULL,         '2026-06-01 10:00:00+00', 100,  10,  1,  1),
    (8, 'https://linkedin.exemplo.test/p8',  'linkedin',  '2026-09-05', '2026-10-01 10:00:00+00', 600,  60,  6,  4);

INSERT INTO post_atividade (id_post, id_atividade) VALUES
    (1, 1),
    (2, 1), (2, 7),
    (3, 1),
    (4, 9),
    (5, 2),
    (6, 2),
    (7, 3);

-- =====================================================================
-- Bloco RC02/RC04 (rankings de participação e de atuação). Ids de participação: 201 a 215.
--   Evento 3 (Hackathon): Bruno em dois papéis na mesma atividade (Organizador e Palestrante),
--       Diego confirmado mas ausente, Kaique desistente (fora das contas).
--   Reunião de Marketing (6) e Campanha (7), ambas do setor Marketing, e a nova Reunião de
--   Projetos (12), do setor Projetos. A Reunião Geral (5) não tem setor.
-- Empates de propósito. Horas fracionadas na reunião de Marketing. Elisa (5) continua sem nada.
-- =====================================================================
INSERT INTO atividade (id_atividade, subtipo, nome, descricao, data_inicio, data_fim, status) OVERRIDING SYSTEM VALUE VALUES
    (12, 'REUNIAO', 'Reunião de Projetos', 'Reunião do setor Projetos', '2026-04-15', '2026-04-15', 'concluida');

INSERT INTO reuniao (id_atividade, pauta, link_ata, id_setor) VALUES
    (12, 'Andamento dos projetos', NULL, 2);

INSERT INTO participacao (id_participacao, id_pessoa, id_atividade, id_papel, data_inscricao,
                          status, presente, horas, frequencia, concluiu) OVERRIDING SYSTEM VALUE VALUES
    -- Evento 3 (Hackathon, 12 e 13/09)
    (201, 1,  3, 1, '2026-09-01', 'concluido',  true,  8,   100, true),   -- Ana, Participante
    (202, 2,  3, 3, '2026-09-01', 'concluido',  true,  8,   100, true),   -- Bruno, Organizador
    (203, 2,  3, 4, '2026-09-01', 'concluido',  true,  1,   100, true),   -- Bruno, Palestrante (2º papel na mesma atividade)
    (204, 3,  3, 1, '2026-09-02', 'concluido',  true,  8,   100, true),   -- Carla
    (205, 4,  3, 1, '2026-09-02', 'confirmado', false, 0,   0,   NULL),  -- Diego, inscrito mas ausente
    (206, 9,  3, 1, '2026-09-03', 'concluido',  true,  6,   75,  true),   -- Igor (externo)
    (207, 11, 3, 1, '2026-09-03', 'desistente', false, 0,   0,   false), -- Kaique (externo), desistiu
    -- Reunião de Marketing (6) e Campanha (7): setor 1
    (208, 1,  6, 1, '2026-04-08', 'concluido',  true,  1.5, 100, NULL),
    (209, 2,  6, 1, '2026-04-08', 'concluido',  true,  1.5, 100, NULL),
    (210, 7,  6, 1, '2026-04-08', 'concluido',  true,  1.5, 100, NULL),
    (211, 1,  7, 3, '2026-02-20', 'concluido',  true,  10,  100, true),   -- Ana, Organizador
    (212, 7,  7, 1, '2026-02-20', 'concluido',  true,  5,   100, true),
    -- Reunião de Projetos (12): setor 2
    (213, 3,  12, 1, '2026-04-15', 'concluido', true,  1,   100, NULL),
    (214, 4,  12, 1, '2026-04-15', 'concluido', true,  1,   100, NULL),
    (215, 7,  12, 1, '2026-04-15', 'concluido', true,  1,   100, NULL);

-- =====================================================================
-- Bloco RC06 (requisitos mais demandados)
--   Python é exigido por 5 atividades (3 como obrigatório); Inglês não é exigido por nenhuma.
--   Níveis nulos em Git (atividade 9) e SQL (atividade 3). Atividades 1, 2 e 3 são eventos; 8 é
--   projeto; 9 e 10 são oferecimentos de AEX.
-- =====================================================================
INSERT INTO requisito (id_requisito, nome, descricao) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Python',             'Programar em Python'),
    (2, 'Estatística básica', 'Média, variância e probabilidade'),
    (3, 'Machine Learning',   'Conceitos de aprendizado de máquina'),
    (4, 'Git',                'Controle de versão'),
    (5, 'SQL',                'Consultas em banco de dados'),
    (6, 'Inglês',             'Leitura técnica');

INSERT INTO atividade_requisito (id_atividade, id_requisito, nivel, obrigatorio) VALUES
    (1, 1, 2, true),  (1, 3, 1, false),
    (2, 2, 1, false),
    (3, 1, 3, true),  (3, 4, 2, true),  (3, 5, NULL, false),
    (8, 1, 4, true),  (8, 3, 3, true),  (8, 4, 1, true),  (8, 5, 2, false),
    (9, 1, 1, false), (9, 4, NULL, false),
    (10, 2, 2, true), (10, 1, 2, false);

-- =====================================================================
-- Bloco RC07 (colaboradores e membros por área ou expertise)
--   Machine Learning (3): Bruno 5, Gabriela 5 (membro e colaboradora), Helena 4 (colaboradora),
--     Ana 3, Carla sem nível; Igor (externo) também declara e não deve aparecer.
--   Estatística (1): Carla 5, Helena 5, Ana 4; Fabio (ex-membro) 2 não deve aparecer.
--   A área Engenharia de Software (3) não tem ninguém.
-- =====================================================================
INSERT INTO area (id_area, nome) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Ciência de Dados'),
    (2, 'Inteligência Artificial'),
    (3, 'Engenharia de Software');

INSERT INTO expertise (id_expertise, nome, id_area) OVERRIDING SYSTEM VALUE VALUES
    (1, 'Estatística',                      1),
    (2, 'Visualização de Dados',            1),
    (3, 'Machine Learning',                 2),
    (4, 'Processamento de Linguagem Natural', 2),
    (5, 'Testes de Software',               3);

INSERT INTO pessoa_expertise (id_pessoa, id_expertise, nivel) VALUES
    (1, 1, 4), (1, 3, 3),                 -- Ana
    (2, 3, 5), (2, 2, 2),                 -- Bruno
    (3, 1, 5), (3, 3, NULL),              -- Carla (nível de ML não informado)
    (4, 2, 3),                            -- Diego
    (6, 1, 2),                            -- Fabio (ex-membro)
    (7, 3, 5), (7, 4, 4),                 -- Gabriela (membro e colaboradora)
    (8, 1, 5), (8, 3, 4),                 -- Helena (colaboradora)
    (9, 3, 3);                            -- Igor (externo)

-- =====================================================================
-- Bloco projeto (RC01, RC02, RC04): equipe do projeto 8 (Previsão de Evasão, de 01/03 a 31/08),
-- no mínimo de 3 membros. Cada um entra com o papel da sua função no projeto:
--   Carla (Diretora de Projetos) planeja, Diego (Supervisor) supervisiona, Gabriela (Membro) executa.
-- Ids de participação deste bloco começam em 301. Elisa (5) continua sem participação.
-- =====================================================================
INSERT INTO participacao (id_participacao, id_pessoa, id_atividade, id_papel, data_inscricao,
                          status, presente, horas, frequencia, concluiu) OVERRIDING SYSTEM VALUE VALUES
    (301, 3, 8, 5, '2026-02-25', 'concluido', true, 10, 100, true),  -- Carla, Diretor
    (302, 4, 8, 6, '2026-02-25', 'concluido', true, 20, 100, true),  -- Diego, Supervisor
    (303, 7, 8, 7, '2026-02-25', 'concluido', true, 40, 100, true);  -- Gabriela, Membro
