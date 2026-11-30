import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from dataprocessor.main import main
from dataprocessor.interfaces.menu import processar_caminhos

CAMINHOS = ["--clientes", "data/clientes.csv", "--transacoes", "data/transacoes.csv",
            "--config", "data/config.json"]


class TestCli(unittest.TestCase):
    def test_gera_relatorio_e_cria_pasta(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = Path(tmp) / "novo" / "output"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([*CAMINHOS, "--formato", "json", "--output", str(saida)]), 0)
            dados = json.loads((saida / "relatorio.json").read_text(encoding="utf-8"))
            self.assertIn("metricas", dados)
            self.assertTrue((saida / "dataprocessor.log").exists())

    def test_arquivo_inexistente_retorna_erro(self):
        with tempfile.TemporaryDirectory() as tmp:
            argv = [*CAMINHOS, "--clientes", "nao_existe.csv", "--output", tmp]
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(argv), 1)

    def test_cli_e_menu_dao_o_mesmo_total_aprovado(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [sys.executable, "-m", "dataprocessor", *CAMINHOS, "--formato", "json", "--output", tmp],
                check=True,
                capture_output=True,
            )
            via_cli = json.loads((Path(tmp) / "relatorio.json").read_text(encoding="utf-8"))
        via_menu = processar_caminhos("data/clientes.csv", "data/transacoes.csv", "data/config.json")
        self.assertEqual(via_cli["metricas"]["total_aprovado"], via_menu.total_aprovado)


if __name__ == "__main__":
    unittest.main()
