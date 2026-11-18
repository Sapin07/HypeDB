"""Filtros: `ParticipacaoService.list(conn, id_pessoa=, id_atividade=, status=, id_papel=)`.
Validação de certificado: `CertificadoService.get(conn, codigo_validacao=...)`."""
from app.models.participacoes import Certificado, Papel, Participacao
from app.services.crud import CrudService


class PapelService(CrudService[Papel]):
    table, model, pk = "papel", Papel, ("id_papel",)


class ParticipacaoService(CrudService[Participacao]):
    table, model, pk = "participacao", Participacao, ("id_participacao",)


class CertificadoService(CrudService[Certificado]):
    table, model, pk = "certificado", Certificado, ("id_certificado",)
