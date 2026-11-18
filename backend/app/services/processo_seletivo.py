from app.models.processo_seletivo import CandidataSe, ProcessoSeletivo
from app.services.crud import CrudService


class ProcessoSeletivoService(CrudService[ProcessoSeletivo]):
    table, model, pk = "processo_seletivo", ProcessoSeletivo, ("id_processo",)


class CandidataSeService(CrudService[CandidataSe]):
    table, model, pk = "candidata_se", CandidataSe, ("id_pessoa", "id_processo", "etapa")
