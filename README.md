# Canceladas e Inutilizadas PA

Aplicativo desktop (Windows) que gera o arquivo SPED Fiscal com as notas **canceladas** e **inutilizadas** (NF-e modelo 55 e NFC-e modelo 65) de empresas do **Pará**, a partir dos relatórios em Excel da SEFAZ e de inutilização.

Atende a competência fiscal do **mês anterior** à data de execução.

## O que ele faz

1. Recebe os relatórios `.xlsx` (SEFAZ e Inutilização) de NF-e e/ou NFC-e.
2. Valida se os caminhos seguem o padrão de pastas da competência.
3. Identifica a empresa pelo código no caminho da pasta (ex.: `...\583 - NOME\...`) e busca os dados cadastrais na planilha matriz.
4. Gera, no diretório escolhido:
   - `SPED CANCELADAS E INUTILIZADAS PA {mês} {ano}.txt` — registro `|0000|` + um `|C100|` por nota (situação `02` cancelada, `05` inutilizada);
   - `Relatorio_Tarefas.txt` — resumo com `MOVIMENTO` / `SEM MOVIMENTO` por tipo de nota.

## Requisitos

- Python 3.12
- [Poetry](https://python-poetry.org/)
- Acesso à unidade de rede `Y:` (planilha matriz e tabela de municípios IBGE — caminhos em `app/controllers/rotina_controller.py`)

## Instalação e execução

```bash
poetry install --no-root
poetry run python main.py
```

## Como usar

1. Escolha o modo: **Todos**, **Apenas NF-e** ou **Apenas NFC-e**.
2. Informe os relatórios SEFAZ e de Inutilização de cada modelo.
3. Informe o diretório de saída.
4. Clique em **Iniciar**.

O botão **?** abre o manual ilustrado (`app/resources/help/manual_instrucao.html`).

### Padrão de caminhos exigido

Sendo `MM AAAA` a competência (ex.: `11 2026`):

| Campo | Regra |
|---|---|
| Relatório SEFAZ NF-e | dentro da pasta `NFE SAIDA` (ou `NFE SAÍDA`); nome do arquivo contém `MM AAAA` |
| Relatório SEFAZ NFC-e | dentro da pasta `NFCE`; nome do arquivo contém `MM AAAA` |
| Relatório Inutilização | dentro de `SEQUENCIAL\MM AAAA` |
| Diretório de saída | a própria pasta `SEQUENCIAL\MM AAAA` |

A empresa precisa estar cadastrada na planilha matriz com UF = `PA`.

## Testes

```bash
poetry run python -m pytest
```

Use `python -m pytest` (e não `pytest` direto): é o `-m` que coloca a raiz do projeto no path para os imports `app.*` funcionarem.

## Gerar o executável

```bash
poetry run pyinstaller canceladas_inutilizadas.spec --noconfirm
```

Gera `dist\canceladas_inutilizadas\` com o `canceladas_inutilizadas.exe` e a pasta `_internal` (distribua a pasta inteira).

Use sempre o `.spec`: o build mínimo pela linha de comando (`pyinstaller --onedir main.py`) gera um `.exe` que o antivírus da máquina retém, e o build falha em `set_exe_build_timestamp`. Se uma tentativa falha deixar `build\` travada, acrescente `--workpath build/outra_pasta`.

## Estrutura

```
main.py                 ponto de entrada
app/
  views/app.py          interface (customtkinter)
  controllers/          RotinaController — orquestra a rotina
  services/             leitura de Excel, validação, processamento, geração do SPED
  models/               Competencia, Empresa, NotaFiscal
  resources/help/       manual em HTML + imagens
tests/                  pytest, espelhando app/
```

---

Departamento de Tecnologia e Inovação
