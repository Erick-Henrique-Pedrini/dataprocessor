from pathlib import Path

from ..config import AppConfig
from ..infra.fontes import fonte_a_partir_de_caminhos
from ..infra.relatorios import GERADORES, criar_gerador
from ..services.processamento import executar_processamento


def processar_caminhos(caminho_clientes, caminho_transacoes, caminho_config):
    fonte = fonte_a_partir_de_caminhos(caminho_clientes, caminho_transacoes, caminho_config)
    return executar_processamento(fonte)


def perguntar_caminhos():
    padrao = AppConfig()
    caminho_clientes = input(f"Caminho do CSV de clientes [{padrao.caminho_clientes}]: ").strip() or padrao.caminho_clientes
    caminho_transacoes = input(f"Caminho do CSV de transações [{padrao.caminho_transacoes}]: ").strip() or padrao.caminho_transacoes
    caminho_config = input(f"Caminho do JSON de config [{padrao.caminho_config}]: ").strip() or padrao.caminho_config
    return caminho_clientes, caminho_transacoes, caminho_config


def processar(caminhos):
    try:
        resultado = processar_caminhos(*caminhos)
    except (OSError, ValueError, KeyError) as erro:
        print(f"[ERRO] Não foi possível processar: {erro}")
        return None
    print(f"Clientes válidos: {len(resultado.clientes)}")
    print(f"Transações válidas: {len(resultado.transacoes)}")
    return resultado


def perguntar_gerador():
    formato = input(f"Formato ({'/'.join(GERADORES)}) [texto]: ").strip() or "texto"
    if formato not in GERADORES:
        print(f"Formato inválido: '{formato}'.")
        return None
    return criar_gerador(formato)


def exibir_relatorio(resultado):
    gerador = perguntar_gerador()
    if gerador:
        print(gerador.render(resultado))


def salvar_relatorio(resultado):
    gerador = perguntar_gerador()
    if not gerador:
        return
    pasta = Path(input("Pasta de saída [output]: ").strip() or "output")
    destino = pasta / f"relatorio.{gerador.extensao}"
    try:
        pasta.mkdir(parents=True, exist_ok=True)
        destino.write_text(gerador.render(resultado), encoding="utf-8")
    except OSError as erro:
        print(f"[ERRO] Não foi possível salvar: {erro}")
        return
    print(f"Relatório salvo em {destino}")


def menu_principal():
    resultado = None
    ultimos_caminhos = None
    while True:
        print("\n=== DataProcessor — Menu ===")
        print("1. Processar dados")
        print("2. Exibir relatório")
        print("3. Sair")
        print("4. Salvar relatório em arquivo")
        print("5. Reprocessar com os últimos caminhos usados")
        opcao = input("Escolha uma opção: ").strip()

        if opcao not in {"1", "2", "3", "4", "5"}:
            print(f"Opção inválida: '{opcao}'. Escolha de 1 a 5.")
        elif opcao == "3":
            break
        elif opcao in {"1", "5"}:
            if opcao == "5" and ultimos_caminhos is None:
                print("Nenhum processamento anterior. Escolha a opção 1 primeiro.")
                continue
            caminhos = perguntar_caminhos() if opcao == "1" else ultimos_caminhos
            novo = processar(caminhos)
            if novo is not None:
                resultado, ultimos_caminhos = novo, caminhos
        elif resultado is None:
            print("Nenhum dado processado ainda. Escolha a opção 1 primeiro.")
        elif opcao == "2":
            exibir_relatorio(resultado)
        else:
            salvar_relatorio(resultado)


if __name__ == "__main__":
    menu_principal()
