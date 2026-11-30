import csv
import io
import json
from abc import ABC, abstractmethod


class GeradorRelatorio(ABC):
    extensao = "txt"

    @abstractmethod
    def render(self, resultado) -> str: ...


class RelatorioTexto(GeradorRelatorio):
    def render(self, resultado):
        m = resultado.metricas
        return "\n".join([
            "=== DataProcessor ===",
            f"Clientes válidos: {len(resultado.clientes)}",
            f"Clientes inválidos: {len(resultado.clientes_invalidos)}",
            f"Transações válidas: {len(resultado.transacoes)}",
            f"Transações inválidas: {len(resultado.transacoes_invalidas)}",
            f"Média de idade: {m['media_idade']:.1f}",
            f"Total aprovado: R$ {m['total_aprovado']:.2f}",
            f"Ticket médio aprovado: R$ {m['ticket_medio_aprovado']:.2f}",
        ])


class RelatorioJson(GeradorRelatorio):
    extensao = "json"

    def render(self, resultado):
        return json.dumps(resultado.to_dict(), ensure_ascii=False, indent=2)


class RelatorioCsv(GeradorRelatorio):
    extensao = "csv"

    def render(self, resultado):
        saida = io.StringIO()
        escritor = csv.writer(saida, lineterminator="\n")
        escritor.writerow(["id", "nome", "email", "idade", "cidade", "data_cadastro"])
        for c in resultado.clientes:
            escritor.writerow([c.id, c.nome, c.email, c.idade, c.cidade, c.data_cadastro])
        return saida.getvalue()


class RelatorioInvalidos(GeradorRelatorio):
    extensao = "invalidos.txt"

    def render(self, resultado):
        linhas = [f"Clientes inválidos ({len(resultado.clientes_invalidos)})"]
        linhas += [
            f"  {item['registro'].identificacao}: {'; '.join(item['erros'])}"
            for item in resultado.clientes_invalidos
        ]
        linhas.append(f"Transações inválidas ({len(resultado.transacoes_invalidas)})")
        linhas += [
            f"  {item['registro'].resumo}: {'; '.join(item['erros'])}"
            for item in resultado.transacoes_invalidas
        ]
        return "\n".join(linhas)


GERADORES = {
    "texto": RelatorioTexto,
    "json": RelatorioJson,
    "csv": RelatorioCsv,
    "invalidos": RelatorioInvalidos,
}


def criar_gerador(formato):
    try:
        return GERADORES[formato]()
    except KeyError:
        raise ValueError(f"formato desconhecido: '{formato}'") from None
