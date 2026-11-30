from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class ResultadoProcessamento:
    clientes: list
    transacoes: list
    clientes_invalidos: list
    transacoes_invalidas: list
    metricas: dict = field(default_factory=dict)

    @property
    def media_idade(self):
        return self.metricas["media_idade"]

    @property
    def total_aprovado(self):
        return self.metricas["total_aprovado"]

    @property
    def ticket_medio_aprovado(self):
        return self.metricas["ticket_medio_aprovado"]

    def to_dict(self):
        return asdict(self)
