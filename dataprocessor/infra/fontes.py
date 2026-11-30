from abc import ABC, abstractmethod

from ..core.transformador import normalizar_cidade
from . import arquivos


class FonteDados(ABC):
    @abstractmethod
    def carregar_clientes(self): ...

    @abstractmethod
    def carregar_transacoes(self): ...

    @abstractmethod
    def carregar_config(self): ...


class FonteDadosArquivos(FonteDados):
    def __init__(self, caminho_clientes, caminho_transacoes, caminho_config):
        self.caminho_clientes = caminho_clientes
        self.caminho_transacoes = caminho_transacoes
        self.caminho_config = caminho_config

    def carregar_clientes(self):
        return arquivos.carregar_clientes(self.caminho_clientes)

    def carregar_transacoes(self):
        return arquivos.carregar_transacoes(self.caminho_transacoes)

    def carregar_config(self):
        return arquivos.carregar_config(self.caminho_config)


class FonteDadosMemoria(FonteDados):
    def __init__(self, clientes=(), transacoes=(), config=None):
        self._clientes = tuple(clientes)
        self._transacoes = tuple(transacoes)
        self._config = dict(config or {})

    def carregar_clientes(self):
        return list(self._clientes)

    def carregar_transacoes(self):
        return list(self._transacoes)

    def carregar_config(self):
        return dict(self._config)


class FonteDadosMemoriaPorCidade(FonteDadosMemoria):
    """Só os clientes de uma cidade e as transações deles."""

    def __init__(self, cidade, clientes=(), transacoes=(), config=None):
        alvo = normalizar_cidade(cidade)
        da_cidade = [c for c in clientes if normalizar_cidade(c.cidade) == alvo]
        ids = {c.id for c in da_cidade}
        super().__init__(da_cidade, [t for t in transacoes if t.cliente_id in ids], config)


def fonte_a_partir_de_caminhos(caminho_clientes, caminho_transacoes, caminho_config) -> FonteDados:
    return FonteDadosArquivos(caminho_clientes, caminho_transacoes, caminho_config)
