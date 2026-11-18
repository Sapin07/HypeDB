from app.models.requisitos import AtividadeRequisito, Requisito
from app.services.crud import CrudService


class RequisitoService(CrudService[Requisito]):
    table, model, pk = "requisito", Requisito, ("id_requisito",)


class AtividadeRequisitoService(CrudService[AtividadeRequisito]):
    table, model, pk = "atividade_requisito", AtividadeRequisito, ("id_atividade", "id_requisito")
