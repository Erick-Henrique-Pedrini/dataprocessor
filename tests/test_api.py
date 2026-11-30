import unittest
from pathlib import Path

try:
    from fastapi.testclient import TestClient

    from dataprocessor.interfaces.api import app, obter_fonte
    from dataprocessor.interfaces.config import Settings, obter_settings
except ImportError:  # extras da API não instalados
    app = None

from dataprocessor.core.entidades import Cliente, Transacao
from dataprocessor.infra.fontes import FonteDadosArquivos, FonteDadosMemoria
from dataprocessor.services.processamento import executar_processamento

CONFIG = {
    "categorias_validas": ["eletronicos", "livros"],
    "status_validos": ["aprovado", "pendente", "recusado"],
    "valor_minimo": 0,
}


def fonte_de_teste():
    return FonteDadosMemoria(
        clientes=[
            Cliente(1, "Ana Lima", "ana@email.com", 40, "Joinville", "2023-01-10"),
            Cliente(2, "Bia Souza", "bia@email.com", 20, "Blumenau", "2023-02-15"),
            Cliente(3, "Sem Email", "", 30, "Curitiba", "2023-03-20"),
        ],
        transacoes=[
            Transacao(1, 1, 100.0, "livros", "2023-05-10", "aprovado"),
            Transacao(2, 2, 50.0, "eletronicos", "2023-05-11", "pendente"),
            Transacao(3, 1, 25.0, "livros", "2023-05-12", "aprovado"),
        ],
        config=CONFIG,
    )


@unittest.skipIf(app is None, "fastapi/httpx não instalados")
class ApiTestCase(unittest.TestCase):
    def setUp(self):
        app.dependency_overrides[obter_fonte] = fonte_de_teste
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_metricas(self):
        corpo = self.client.get("/metricas").json()
        self.assertEqual(corpo["clientes_validos"], 2)
        self.assertEqual(corpo["clientes_invalidos"], 1)
        self.assertEqual(corpo["total_aprovado"], 125.0)

    def test_metricas_iguais_ao_service(self):
        esperado = executar_processamento(fonte_de_teste())
        corpo = self.client.get("/metricas").json()
        self.assertEqual(corpo["total_aprovado"], esperado.total_aprovado)
        self.assertEqual(corpo["media_idade"], esperado.media_idade)

    def test_motivos_invalidos(self):
        corpo = self.client.get("/metricas").json()
        self.assertEqual(len(corpo["motivos_invalidos"]), 1)

    def test_cliente_existente(self):
        self.assertEqual(self.client.get("/clientes/1").status_code, 200)

    def test_cliente_inexistente_devolve_404(self):
        resposta = self.client.get("/clientes/99")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("99", resposta.json()["detail"])

    def test_cliente_invalido_nao_e_recurso(self):
        self.assertEqual(self.client.get("/clientes/3").status_code, 404)

    def test_id_nao_numerico_devolve_422(self):
        self.assertEqual(self.client.get("/clientes/abc").status_code, 422)

    def test_filtra_transacoes_por_status(self):
        corpo = self.client.get("/transacoes", params={"status": "aprovado"}).json()
        self.assertEqual([t["id"] for t in corpo], [1, 3])

    def test_filtra_transacoes_por_cliente_id(self):
        corpo = self.client.get("/transacoes", params={"cliente_id": 2}).json()
        self.assertEqual([t["id"] for t in corpo], [2])
        self.assertEqual(self.client.get("/transacoes?cliente_id=abc").status_code, 422)

    def test_status_invalido_devolve_422(self):
        self.assertEqual(self.client.get("/transacoes?status=xyz").status_code, 422)

    def test_transacao_por_id(self):
        self.assertEqual(self.client.get("/transacoes/2").status_code, 200)
        self.assertEqual(self.client.get("/transacoes/99").status_code, 404)

    def test_relatorio_csv_tem_content_type(self):
        resposta = self.client.get("/relatorio/csv")
        self.assertTrue(resposta.headers["content-type"].startswith("text/csv"))

    def test_formato_inexistente_devolve_422(self):
        self.assertEqual(self.client.get("/relatorio/xml").status_code, 422)

    def test_relatorio_json(self):
        self.assertEqual(self.client.get("/relatorio").json()["metricas"]["total_aprovado"], 125.0)

    def test_fonte_indisponivel_devolve_503(self):
        app.dependency_overrides[obter_fonte] = lambda: FonteDadosArquivos("x.csv", "y.csv", "z.json")
        resposta = self.client.get("/metricas")
        self.assertEqual(resposta.status_code, 503)
        self.assertIn("Fonte de dados indisponível", resposta.json()["detail"])


@unittest.skipIf(app is None, "fastapi/httpx não instalados")
class SettingsTestCase(unittest.TestCase):
    def tearDown(self):
        app.dependency_overrides.clear()

    def test_pasta_inexistente_devolve_503(self):
        app.dependency_overrides[obter_settings] = lambda: Settings(data_dir=Path("/nao/existe"))
        self.assertEqual(TestClient(app).get("/metricas").status_code, 503)

    def test_log_level_vem_do_settings_sobrescrito(self):
        lidos = []

        def settings_de_teste():
            lidos.append(Settings(data_dir=Path("data"), log_level="DEBUG"))
            return lidos[-1]

        app.dependency_overrides[obter_settings] = settings_de_teste
        self.assertEqual(TestClient(app).get("/metricas").status_code, 200)
        self.assertEqual(lidos[0].log_level, "DEBUG")

    def test_pasta_alternativa(self):
        app.dependency_overrides[obter_settings] = lambda: Settings(data_dir=Path("data"))
        self.assertEqual(TestClient(app).get("/metricas").status_code, 200)


@unittest.skipIf(app is None, "fastapi/httpx não instalados")
class ProcessarTestCase(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def corpo(self, **mudancas):
        base = {
            "clientes": [{"id": 1, "nome": "Ana", "email": "ana@email.com", "idade": 30,
                          "cidade": "Joinville", "data_cadastro": "2023-01-10"}],
            "transacoes": [{"id": 1, "cliente_id": 1, "valor": 10.5, "categoria": "livros",
                            "data": "2023-05-10", "status": "aprovado"}],
            "config": CONFIG,
        }
        base.update(mudancas)
        return base

    def test_processa_corpo_valido(self):
        resposta = self.client.post("/processar", json=self.corpo())
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["total_aprovado"], 10.5)

    def test_regra_de_negocio_ainda_vem_do_core(self):
        transacao = {"id": 1, "cliente_id": 1, "valor": 10.5, "categoria": "inexistente",
                     "data": "2023-05-10", "status": "aprovado"}
        corpo = self.client.post("/processar", json=self.corpo(transacoes=[transacao])).json()
        self.assertEqual(corpo["transacoes_invalidas"], 1)

    def test_idade_nao_numerica_devolve_422(self):
        cliente = {"id": 1, "nome": "Ana", "email": "ana@email.com", "idade": "trinta"}
        self.assertEqual(self.client.post("/processar", json=self.corpo(clientes=[cliente])).status_code, 422)

    def test_corpo_mal_formado_devolve_422(self):
        resposta = self.client.post("/processar", json={"clientes": "nao-e-lista"})
        self.assertEqual(resposta.status_code, 422)


if __name__ == "__main__":
    unittest.main()
