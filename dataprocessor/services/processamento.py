from dataclasses import replace

from ..core.metricas import media_idade, ticket_medio_aprovado, total_aprovado
from ..core.resultados import ResultadoProcessamento
from ..core.transformador import transformar_clientes, transformar_transacoes
from ..core.validador import separar_registros, validar_cliente, validar_transacao
from ..infra.fontes import fonte_a_partir_de_caminhos


def _validar(fonte):
    clientes_raw = fonte.carregar_clientes()
    transacoes_raw = fonte.carregar_transacoes()
    config = fonte.carregar_config()

    clientes_validos, clientes_invalidos = separar_registros(clientes_raw, validar_cliente)
    ids_validos = {c.id for c in clientes_validos}
    transacoes_validas, transacoes_invalidas = separar_registros(
        transacoes_raw, validar_transacao, ids_clientes=ids_validos, config=config
    )

    return ResultadoProcessamento(
        clientes=clientes_validos,
        transacoes=transacoes_validas,
        clientes_invalidos=clientes_invalidos,
        transacoes_invalidas=transacoes_invalidas,
    )


def executar_validacao_apenas(caminho_clientes, caminho_transacoes, caminho_config):
    """Lê e valida, sem transformar nem calcular métricas."""
    return _validar(fonte_a_partir_de_caminhos(caminho_clientes, caminho_transacoes, caminho_config))


def executar_processamento(fonte):
    validado = _validar(fonte)
    clientes = transformar_clientes(validado.clientes)
    transacoes = transformar_transacoes(validado.transacoes)

    return replace(
        validado,
        clientes=clientes,
        transacoes=transacoes,
        metricas={
            "media_idade": media_idade(clientes),
            "total_aprovado": total_aprovado(transacoes),
            "ticket_medio_aprovado": ticket_medio_aprovado(transacoes),
        },
    )
