import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dataprocessor.interfaces.menu import menu_principal, processar_caminhos


def rodar(entradas):
    saida = io.StringIO()
    with mock.patch("builtins.input", side_effect=entradas), contextlib.redirect_stdout(saida):
        menu_principal()
    return saida.getvalue()


class ProcessarCaminhosTestCase(unittest.TestCase):
    def test_processa_dataset_padrao(self):
        resultado = processar_caminhos(
            "data/clientes.csv",
            "data/transacoes.csv",
            "data/config.json",
        )
        self.assertEqual(resultado.total_aprovado, 150.50)


class TestMenu(unittest.TestCase):
    def test_opcao_invalida(self):
        self.assertIn("Opção inválida", rodar(["9", "3"]))

    def test_relatorio_sem_processar(self):
        self.assertIn("Nenhum dado processado", rodar(["2", "3"]))

    def test_processar_e_exibir(self):
        texto = rodar(["1", "", "", "", "2", "texto", "3"])
        self.assertIn("Clientes válidos", texto)
        self.assertIn("=== DataProcessor ===", texto)

    def test_salvar_relatorio(self):
        with tempfile.TemporaryDirectory() as tmp:
            rodar(["1", "", "", "", "4", "json", tmp, "3"])
            dados = json.loads((Path(tmp) / "relatorio.json").read_text(encoding="utf-8"))
        self.assertEqual(dados["metricas"]["total_aprovado"], 150.50)

    def test_salvar_sem_processar_e_em_destino_invalido(self):
        self.assertIn("Nenhum dado processado", rodar(["4", "3"]))
        with tempfile.NamedTemporaryFile() as arquivo:
            saida = rodar(["1", "", "", "", "4", "texto", arquivo.name, "3"])
        self.assertIn("[ERRO] Não foi possível salvar", saida)

    def test_reprocessar_usa_ultimos_caminhos_bem_sucedidos(self):
        self.assertIn("Nenhum processamento anterior", rodar(["5", "3"]))
        # a falha com "nao.csv" não substitui os caminhos bons; "5" não pergunta nada
        saida = rodar(["1", "", "", "", "1", "nao.csv", "", "", "5", "3"])
        self.assertEqual(saida.count("Clientes válidos: 2"), 2)


if __name__ == "__main__":
    unittest.main()
