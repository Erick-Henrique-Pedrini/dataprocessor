import unittest

from dataprocessor.config import carregar_configuracao_cli
from dataprocessor.core.entidades import Cliente, Transacao
from dataprocessor.infra.fontes import (
    FonteDados,
    FonteDadosArquivos,
    FonteDadosMemoria,
    FonteDadosMemoriaPorCidade,
)
from dataprocessor.services.processamento import executar_processamento, executar_validacao_apenas

CONFIG = {"categorias_validas": ["livros"], "status_validos": ["aprovado"], "valor_minimo": 0}


class ProcessamentoTestCase(unittest.TestCase):
    def test_fonte_dados_e_uma_abc(self):
        with self.assertRaises(TypeError):
            FonteDados()

    def test_dataset_oficial(self):
        res = executar_processamento(
            FonteDadosArquivos("data/clientes.csv", "data/transacoes.csv", "data/config.json")
        )
        self.assertEqual((len(res.clientes), len(res.transacoes)), (2, 2))
        self.assertEqual(res.media_idade, 39.5)
        self.assertEqual(res.total_aprovado, 150.50)

    def test_service_aceita_fonte_em_memoria(self):
        clientes = [
            Cliente(1, "  ana LIMA ", "ANA@x.com", 30, "São Paulo", "2023-01-01"),
            Cliente(2, "", "invalido", -1, "X", "nope"),
        ]
        transacoes = [
            Transacao(1, 1, 100.0, "livros", "2023-01-01", "aprovado"),
            Transacao(2, 2, 50.0, "livros", "2023-01-01", "aprovado"),
        ]
        res = executar_processamento(FonteDadosMemoria(clientes, transacoes, CONFIG))
        self.assertEqual([c.nome for c in res.clientes], ["Ana Lima"])
        self.assertEqual(len(res.clientes_invalidos), 1)
        self.assertEqual(len(res.transacoes), 1)  # transação do cliente 2 é inválida
        self.assertEqual(res.total_aprovado, 100.0)

    def test_memoria_copia_os_dados_recebidos(self):
        clientes = []
        fonte = FonteDadosMemoria(clientes)
        clientes.append(Cliente(1, "Ana", "a@x.com", 30, "X", "2023-01-01"))
        self.assertEqual(fonte.carregar_clientes(), [])

    def test_id_invalido_e_rejeitado(self):
        clientes = [Cliente(None, "Teste", "t@x.com", 30, "X", "2023-01-01")]
        res = executar_processamento(FonteDadosMemoria(clientes, config=CONFIG))
        self.assertEqual(res.clientes, [])
        self.assertIn("id inválido", res.clientes_invalidos[0]["erros"])

    def test_validacao_apenas_nao_transforma_nem_calcula(self):
        res = executar_validacao_apenas("data/clientes.csv", "data/transacoes.csv", "data/config.json")
        self.assertEqual((len(res.clientes), len(res.clientes_invalidos)), (2, 3))
        self.assertEqual(res.metricas, {})

    def test_fonte_filtrada_por_cidade(self):
        clientes = [
            Cliente(1, "Ana", "a@x.com", 30, "São Paulo", "2023-01-01"),
            Cliente(2, "Bia", "b@x.com", 30, "Curitiba", "2023-01-01"),
        ]
        transacoes = [Transacao(i, i, 10.0, "livros", "2023-01-01", "aprovado") for i in (1, 2)]
        res = executar_processamento(FonteDadosMemoriaPorCidade(" sao paulo ", clientes, transacoes, CONFIG))
        self.assertEqual([c.id for c in res.clientes], [1])
        self.assertEqual([t.id for t in res.transacoes], [1])
        self.assertEqual(res.transacoes_invalidas, [])

    def test_configuracao_cli_com_fallback(self):
        config = carregar_configuracao_cli(["--clientes", "outro.csv"])
        self.assertEqual(config.caminho_clientes, "outro.csv")
        self.assertEqual(config.caminho_config, "data/config.json")


if __name__ == "__main__":
    unittest.main()
