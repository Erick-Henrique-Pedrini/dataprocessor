import json
import unittest
from dataclasses import replace

from dataprocessor.core.entidades import Cliente, Transacao
from dataprocessor.core.resultados import ResultadoProcessamento
from dataprocessor.infra.relatorios import (
    GeradorRelatorio,
    RelatorioCsv,
    RelatorioJson,
    RelatorioTexto,
    criar_gerador,
)

RESULTADO = ResultadoProcessamento(
    clientes=[Cliente(1, "Joao Silva", "joao@email.com", 34, "Joinville", "2023-01-10")],
    transacoes=[],
    clientes_invalidos=[],
    transacoes_invalidas=[],
    metricas={"media_idade": 34.0, "total_aprovado": 150.50, "ticket_medio_aprovado": 150.50},
)


class RelatoriosTestCase(unittest.TestCase):
    def test_gerador_relatorio_e_uma_abc(self):
        self.assertTrue(issubclass(RelatorioTexto, GeradorRelatorio))
        with self.assertRaises(TypeError):
            GeradorRelatorio()

    def test_texto_exibe_metricas(self):
        texto = RelatorioTexto().render(RESULTADO)
        self.assertIn("Clientes válidos: 1", texto)
        self.assertIn("Total aprovado: R$ 150.50", texto)

    def test_json_preserva_dados(self):
        documento = json.loads(RelatorioJson().render(RESULTADO))
        self.assertEqual(documento["metricas"]["total_aprovado"], 150.50)

    def test_csv_produz_cabecalho_e_linhas(self):
        saida = RelatorioCsv().render(RESULTADO)
        self.assertIn("id,nome,email,idade,cidade,data_cadastro", saida)
        self.assertIn("1,Joao Silva,joao@email.com,34,Joinville,2023-01-10", saida)

    def test_invalidos_lista_identificacao_e_erros(self):
        resultado = replace(
            RESULTADO,
            clientes_invalidos=[{"registro": RESULTADO.clientes[0], "erros": ["nome vazio", "x"]}],
            transacoes_invalidas=[
                {"registro": Transacao(3, 9, -5.0, "livros", "2023-01-01", "pendente"), "erros": ["valor"]}
            ],
        )
        texto = criar_gerador("invalidos").render(resultado)
        self.assertIn("#1 Joao Silva: nome vazio; x", texto)
        self.assertIn("#3 | R$ -5.00 | pendente: valor", texto)

    def test_formato_desconhecido(self):
        with self.assertRaises(ValueError):
            criar_gerador("xml")


if __name__ == "__main__":
    unittest.main()
