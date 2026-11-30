import argparse
import logging
import sys
from pathlib import Path

from .infra.fontes import fonte_a_partir_de_caminhos
from .infra.relatorios import GERADORES, criar_gerador
from .services.processamento import executar_processamento

logger = logging.getLogger("dataprocessor")


def configurar_parser():
    parser = argparse.ArgumentParser(prog="dataprocessor", description="Processa clientes e transações.")
    parser.add_argument("--clientes", required=True)
    parser.add_argument("--transacoes", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--formato", choices=sorted(GERADORES), default="texto")
    parser.add_argument("--output", type=Path, default=Path("output"), help="diretório de saída")
    return parser


def main(argv=None):
    args = configurar_parser().parse_args(argv)
    saida = args.output
    saida.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=saida / "dataprocessor.log",
        level=logging.INFO,
        force=True,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logger.info("Iniciando processamento")
    try:
        fonte = fonte_a_partir_de_caminhos(args.clientes, args.transacoes, args.config)
        resultado = executar_processamento(fonte)
        gerador = criar_gerador(args.formato)
        destino = saida / f"relatorio.{gerador.extensao}"
        relatorio = gerador.render(resultado)
        destino.write_text(relatorio, encoding="utf-8")
    except (OSError, ValueError, KeyError) as erro:
        logger.exception("falha ao processar")
        print(f"[ERRO] {erro}", file=sys.stderr)
        return 1
    logger.info(
        "Processamento concluído: %d clientes e %d transações válidos",
        len(resultado.clientes),
        len(resultado.transacoes),
    )
    logger.info("relatório salvo em %s", destino)
    print(relatorio)
    return 0
