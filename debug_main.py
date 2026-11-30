from dataprocessor.config import carregar_configuracao_cli
from dataprocessor.infra.relatorios import criar_gerador
from dataprocessor.services.processamento import executar_validacao_apenas


def main(argv=None):
    c = carregar_configuracao_cli(argv)
    resultado = executar_validacao_apenas(c.caminho_clientes, c.caminho_transacoes, c.caminho_config)
    print("=== DataProcessor (debug) ===")
    print(f"Clientes válidos: {len(resultado.clientes)}")
    print(f"Transações válidas: {len(resultado.transacoes)}")
    print(criar_gerador("invalidos").render(resultado))


if __name__ == "__main__":
    main()
