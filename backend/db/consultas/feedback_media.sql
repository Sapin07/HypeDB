-- origem: app/services/feedbacks.py :: FeedbackService.media_nota
SELECT avg(nota)::float AS media, count(nota) AS total FROM feedback WHERE id_atividade = %s
