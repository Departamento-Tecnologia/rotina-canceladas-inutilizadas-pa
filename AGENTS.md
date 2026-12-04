# AGENTS.md

Guia para agentes de código neste repositório. Visão geral e uso: ver `README.md`.

## Projeto

App desktop em Python 3.12 (customtkinter + pandas) que lê relatórios Excel de notas canceladas/inutilizadas (NF-e 55 / NFC-e 65) de empresas do Pará e gera um SPED Fiscal `.txt`.

## Comandos

```bash
poetry install --no-root                    # dependências (inclui dev)
poetry run python main.py         # abre a interface
poetry run python -m pytest       # testes — sempre com "python -m", senão "app" não é importável
```

## Arquitetura (MVC)

Fluxo: `App` (view) → `ValidadorCaminhos` → `RotinaController.executar()` → services → arquivos de saída.

| Camada | Arquivo | Responsabilidade |
|---|---|---|
| View | `app/views/app.py` | Interface, coleta de caminhos, mensagens ao usuário. Sem regra de negócio. |
| Controller | `app/controllers/rotina_controller.py` | Orquestra os services conforme o modo (`todos`, `nfe`, `nfce`). Guarda os caminhos de rede e os cabeçalhos esperados. |
| Service | `validador_caminhos.py` | Valida o padrão de pastas/nomes; devolve lista de erros (não levanta exceção). |
| Service | `localizador_fonte_de_dados.py` | Acha o `FISCAL_MATRIZ-MM-AAAA.xlsx` mais recente. |
| Service | `buscador_empresa.py` | Extrai o código da empresa do caminho (`\123 - `) e busca os dados na matriz + tabela IBGE. Só UF `PA`. |
| Service | `leitor_excel.py` | Lê os Excel; localiza a linha de cabeçalho nos relatórios de inutilização. |
| Service | `processador_canceladas.py` | Filtra `Situacao == "Cancelada"` → `NotaFiscal` situação `02`. |
| Service | `processador_inutilizadas.py` | Filtra pela competência e expande o intervalo Inicial–Final → `NotaFiscal` situação `05`. |
| Service | `gerador_sped.py` | Escreve o SPED (`|0000|` + `|C100|`) e o `Relatorio_Tarefas.txt`. |
| Model | `app/models/` | `Competencia` (mês anterior a hoje), `Empresa`, `NotaFiscal` (`linha_sped()`). |

## Convenções

- Código, nomes, docstrings e mensagens em **português**.
- Uma classe por arquivo; arquivo em `snake_case`, classe em `PascalCase`.
- Imports absolutos a partir de `app.` (`from app.services... import ...`).
- Formatação conforme `.editorconfig`: UTF-8, LF, 4 espaços.
- Erros de negócio: `raise ValueError`/`FileNotFoundError` com mensagem legível — a view mostra o texto direto ao usuário em um `messagebox`.
- Processadores devolvem `None` (não lista vazia) quando não há movimento; o controller e o gerador dependem disso.
- Commits: Conventional Commits (commitizen está nas dependências de dev).

## Testes

- `tests/` espelha `app/`. Planilhas são simuladas com `DataFrame` + `unittest.mock.patch` em `read_excel`; sistema de arquivos com `tmp_path`. Nenhum teste deve depender da unidade `Y:`.
- Estão vazios (a escrever): `test_empresa.py`, `test_gerador_sped.py`, `test_processador_canceladas.py`, `test_processador_inutilizadas.py`. Sem testes também: `LeitorExcel`, `ValidadorCaminhos`, `RotinaController`.
- Lógica nova em service/model vem com teste.

## Armadilhas

- **`__init__.py` está no `.gitignore`**: os pacotes funcionam como namespace packages. Não crie nem versione `__init__.py`.
- **Datas vêm de `date.today()`** (`Competencia`, `GeradorSped._cabecalho`): em testes, faça patch da data em vez de depender do dia de execução.
- **Caminhos de rede fixos** (`Y:\...`) em `rotina_controller.py` e `app/views/app.py`: fora da rede da empresa a rotina completa não roda; teste os services isoladamente.
- **Colunas das planilhas são contrato externo** (`Situacao`, `Serie`, `Numero_nota`, `Chave_nota`, `Número Inicial`, `Data/Hora` na NF-e vs `Data|Hora` na NFC-e, `COD_EMPRESA`, `ESTADO`...): não renomeie sem confirmar o layout real do relatório.
- **Layout do SPED** (`|0000|`, `|C100|`, o `k` final do arquivo): é consumido por outro sistema; não altere a quantidade de campos/pipes sem pedido explícito.
- **Versão exibida** fica em `VERSAO` dentro de `app/views/app.py` (não em `pyproject.toml`); atualize lá ao lançar versão.
- **Executável**: build só pelo spec (`poetry run pyinstaller canceladas_inutilizadas.spec --noconfirm`, modo onedir com `_internal`). `abrir_ajuda` procura o manual em `sys._MEIPASS/app/resources`, por isso o spec empacota `app/resources` nesse caminho. O build mínimo pela linha de comando gera um `.exe` que o antivírus retém (falha em `set_exe_build_timestamp`).
- Ao mudar o fluxo da interface ou as regras de caminho, atualize também `app/resources/help/manual_instrucao.html`.

## Build do executável (PyInstaller)

Comando: `poetry run pyinstaller canceladas_inutilizadas.spec --noconfirm` → `dist/canceladas_inutilizadas/` (`.exe` + `_internal`; distribuir a pasta inteira).

Histórico do problema (dez/2026), para não repetir a investigação:

- **Sintoma**: build falha com `RuntimeError: Execution of 'set_exe_build_timestamp' failed` / `Permission denied`. O `.exe` recém-criado em `build/` fica travado por minutos e depois some; o PyInstaller só insiste por ~4 s.
- **Causa**: a forma de construir, não o código. O build mínimo pela linha de comando (`pyinstaller --onedir ... main.py`) falha; o mesmo projeto com um spec no formato do `DRS.spec` passa.
- **Descartado** (testado um por vez, todos continuaram falhando): versão do PyInstaller (6.19 e 6.21), pasta de build, ícone, nome do executável.
- **Não isolado**: qual opção do spec faz a diferença (`collect_submodules('pandas')`, `hiddenimports` ou `upx=False`). Não remova nenhuma delas sem testar o build.
- **Hipótese não confirmada**: o Bitdefender Endpoint Security da máquina retém o `.exe`. Não foi encontrado registro de detecção. Não tente desativar nem contornar o antivírus; se o build voltar a falhar, o caminho é pedir exclusão a quem o administra.

Pendências:

- `canceladas_inutilizadas.spec` está no `.gitignore` (não versionado). O DRS versiona o dele; avaliar fazer o mesmo, senão o spec precisa ser recriado em cada máquina.
- Uma tentativa falha pode deixar `build/canceladas_inutilizadas/` presa (erro em `copyfile` do bootloader). Solução: `--workpath build/spec` ou apagar `build/`.
- O spec não define ícone (o projeto não tem `.ico`).
- Do executável só foi verificado que a janela abre. Falta testar a rotina completa com planilhas reais e o botão de ajuda.
- `poetry install` precisa de `--no-root` (o projeto não é um pacote instalável).
