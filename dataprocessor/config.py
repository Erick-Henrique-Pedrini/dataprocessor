import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    caminho_clientes: str = "data/clientes.csv"
    caminho_transacoes: str = "data/transacoes.csv"
    caminho_config: str = "data/config.json"


def carregar_configuracao_padrao() -> AppConfig:
    return AppConfig()


def carregar_configuracao_cli(argv=None) -> AppConfig:
    padrao = carregar_configuracao_padrao()
    parser = argparse.ArgumentParser(description="Caminhos opcionais do DataProcessor.")
    parser.add_argument("--clientes", default=padrao.caminho_clientes)
    parser.add_argument("--transacoes", default=padrao.caminho_transacoes)
    parser.add_argument("--config", default=padrao.caminho_config)
    args = parser.parse_args(argv)
    return AppConfig(args.clientes, args.transacoes, args.config)
