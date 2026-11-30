# DataProcessor

Lê clientes e transações (CSV) e regras (JSON), valida, normaliza, calcula métricas e gera relatórios em texto, JSON ou CSV. Três portas de entrada: CLI, menu interativo e API REST.

## Arquitetura (hexagonal: portas e adaptadores)

```
main.py (CLI)   interfaces/menu.py   interfaces/api.py (REST)
       \               |                  /
        fonte_a_partir_de_caminhos / executar_processamento
                       |
               ResultadoProcessamento
```

- `core/`: entidades, resultado e regras puras (validação, transformação, métricas). Não importa `infra` nem `interfaces`.
- `infra/`: `FonteDados` (arquivos e memória) e `GeradorRelatorio` (texto, JSON, CSV, inválidos).
- `services/`: `executar_processamento`, o caso de uso único.
- `interfaces/`: portas de entrada (menu, API, schemas, config). Nenhuma decide regra de negócio.

Checklist de portabilidade: adicionar uma interface não exige mudar `core/`; trocar CSV por outra fonte não exige mudar `services/`; teste de negócio não precisa de arquivo em disco (`FonteDadosMemoria`).

## Executar

```
python -m dataprocessor --clientes data/clientes.csv --transacoes data/transacoes.csv \
  --config data/config.json --formato json --output output/
python -m dataprocessor.interfaces.menu
python debug_main.py            # só validação; aceita --clientes, --transacoes, --config
```

O formato `invalidos` (CLI e menu) lista os registros rejeitados e os motivos. O menu também salva o relatório em arquivo e reprocessa os últimos caminhos.

`data/` tem o dataset oficial do curso; `data_completo/` guarda o conjunto maior (100 clientes).

## API

```
pip install -e ".[api]"
uvicorn dataprocessor.interfaces.api:app --reload
```

Documentação interativa em `http://127.0.0.1:8000/docs`.

| Rota | Descrição |
|---|---|
| `GET /relatorio` | resultado completo em JSON |
| `GET /relatorio/{formato}` | `texto`, `json` ou `csv` (422 se outro) |
| `GET /clientes` | clientes válidos |
| `GET /clientes/{id}` | 404 se não existe ou é inválido |
| `GET /metricas` | contagens, média de idade, total aprovado, motivos inválidos |
| `GET /transacoes?status=&categoria=&cliente_id=` | filtros combináveis |
| `GET /transacoes/{id}` | 404 se não existe |
| `POST /processar` | processa dados enviados no corpo, sem arquivos |

Status: `200` sucesso, `404` não encontrado, `422` entrada inválida, `503` fonte de dados indisponível.

Configuração por ambiente:

```
DATAPROCESSOR_DATA_DIR=/outra/pasta DATAPROCESSOR_LOG_LEVEL=DEBUG uvicorn dataprocessor.interfaces.api:app
```

## Testes

```
python -m unittest discover -s tests -v
```

Sem `fastapi`/`httpx` instalados, os testes da API aparecem como `skipped`.
