import pytest
from pathlib import Path

from app.services.localizador_fonte_de_dados import LocalizadorFonteDeDados

def _criar_estrutura(raiz: Path, arquivos_por_ano: dict[str, list[str]]):
    """
    Cria pasta de ano e arquivos dentro, conforme o dict.
    Ex.: {"2026": ["FISCAL_MATRIZ-03-2026.xlsx"]}
    """

    for ano, nomes in arquivos_por_ano.items():
        pasta = raiz / ano
        pasta.mkdir(parents=True, exist_ok=True)

        for nome in nomes:
            (pasta / nome).write_bytes(b"")

def test_localiza_arquivo_mais_recente_do_ano_mais_recente(tmp_path):
    _criar_estrutura(tmp_path, {
        "2025": ["FISCAL_MATRIZ-11-2025.xlsx", "FISCAL_MATRIZ-12-2025.xlsx"],
        "2026": ["FISCAL_MATRIZ-01-2026.xlsx", "FISCAL_MATRIZ-03-2026.xlsx"],
    })

    arquivo = LocalizadorFonteDeDados(tmp_path).localizar_mais_recente()

    assert Path(arquivo).name == "FISCAL_MATRIZ-03-2026.xlsx"
    assert Path(arquivo).parent.name == "2026"

def test_pega_maior_mes_dentro_do_ano_mais_recente(tmp_path):
    _criar_estrutura(tmp_path, {
        "2026": [
            "FISCAL_MATRIZ-01-2026.xlsx",
            "FISCAL_MATRIZ-07-2026.xlsx",
            "FISCAL_MATRIZ-05-2026.xlsx",
        ],
    })

    arquivo = LocalizadorFonteDeDados(tmp_path).localizar_mais_recente()

    assert Path(arquivo).name == "FISCAL_MATRIZ-07-2026.xlsx"

def test_pula_ano_vazio_e_usa_proximo(tmp_path):
    """
    Se o ano mais recente não tiver válidos, cai pro anterior.
    """

    _criar_estrutura(tmp_path, {
        "2026": [],
        "2025": ["FISCAL_MATRIZ-12-2025.xlsx"]
    })

    arquivo = LocalizadorFonteDeDados(tmp_path).localizar_mais_recente()

    assert Path(arquivo).name == "FISCAL_MATRIZ-12-2025.xlsx"

def test_ignora_arquivos_fora_do_padrao(tmp_path):
    _criar_estrutura(tmp_path, {
        "2026": [
            "relatorio.xlsx",
            "FISCAL_MATRIZ-03-2026.pdf",
            "FISCAL-MATRIZ-03-2026.xlsx",
            "FISCAL_MATRIZ-03-2026.xlsx"
        ],
    })

    arquivo = LocalizadorFonteDeDados(tmp_path).localizar_mais_recente()

    assert Path(arquivo).name == "FISCAL_MATRIZ-03-2026.xlsx"

def test_ignora_pasta_que_nao_sao_ano(tmp_path):
    _criar_estrutura(tmp_path, {
        "backup": ["FISCAL_MATRIZ-12-2099.xlsx"],
        "2026": ["FISCAL_MATRIZ-03-2026.xlsx"],
    })

    arquivo = LocalizadorFonteDeDados(tmp_path).localizar_mais_recente()

    assert Path(arquivo).name == "FISCAL_MATRIZ-03-2026.xlsx"

def test_erro_quando_diretorio_nao_existe(tmp_path):
    inexistente = tmp_path / "nao_existe"

    with pytest.raises(FileNotFoundError, match="Diretório da fonte de dados"):
        LocalizadorFonteDeDados(inexistente).localizar_mais_recente()

def test_erro_quando_nao_ha_arquivos_validos(tmp_path):
    _criar_estrutura(tmp_path, {
        "2026": ["outro_arquivo.xlsx"],
        "2025": [],
    })

    with pytest.raises(FileNotFoundError, match="Nenhum arquivo FISCAL_MATRIZ"):
        LocalizadorFonteDeDados(tmp_path).localizar_mais_recente()
