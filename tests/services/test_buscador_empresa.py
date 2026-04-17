from unittest.mock import patch

import pytest
from pandas import DataFrame

from app.services.buscador_empresa import BuscadorEmpresa


def _df_matriz(linhas):
    """
    Monta um DataFrame no formato da planilha matriz.
    linhas: lista de dicts com chaves COD_EMPRESA, NOME_EMPRESA, CNPJ, IE, ESTADO, CIDADE.
    """
    colunas = ["COD_EMPRESA", "NOME_EMPRESA", "CNPJ", "IE", "ESTADO", "CIDADE"]
    return DataFrame(linhas, columns=colunas)


def _df_municipio(linhas=None):
    """
    Monta um DataFrame no formato da planilha IBGE.
    """
    if linhas is None:
        linhas = [
            {"NOME CIDADE": "BELÉM", "COD. MUNICIPIO": 1501402, "ESTADO": "PA"},
            {"NOME CIDADE": "ANANINDEUA", "COD. MUNICIPIO": 1500800, "ESTADO": "PA"},
            {"NOME CIDADE": "SÃO PAULO", "COD. MUNICIPIO": 3550308, "ESTADO": "SP"},
        ]
    return DataFrame(linhas, columns=["NOME CIDADE", "COD. MUNICIPIO", "ESTADO"])


def _buscador():
    return BuscadorEmpresa("fake_matriz.xlsx", "fake_ibge.xls")


def test_busca_empresa_pa_com_sucesso():
    df_matriz = _df_matriz([
        {
            "COD_EMPRESA": 583,
            "NOME_EMPRESA": "ARAUJO E ARAUJO MEDICAMENTOS LTDA",
            "CNPJ": "37.175.085/0001-59",
            "IE": "15.123.456-7",
            "ESTADO": "PA",
            "CIDADE": "BELÉM",
        }
    ])
    caminho = r"Y:\AUDITORIAS FISCAIS\583 - ARAUJO E ARAUJO MEDICAMENTOS LTDA\2026\NFCE\03 2026.xlsx"

    with patch(
        "app.services.buscador_empresa.read_excel",
        side_effect=[df_matriz, _df_municipio()],
    ):
        empresa = _buscador().buscar(caminho)

    assert empresa.cod_empresa == 583
    assert empresa.nome == "ARAUJO E ARAUJO MEDICAMENTOS LTDA"
    assert empresa.uf == "PA"
    assert empresa.cod_municipio == 1501402


def test_cnpj_e_ie_sao_limpos_de_pontuacao():
    df_matriz = _df_matriz([
        {
            "COD_EMPRESA": 1,
            "NOME_EMPRESA": "EMPRESA TESTE",
            "CNPJ": "37.175.085/0001-59",
            "IE": "15.123.456-7",
            "ESTADO": "PA",
            "CIDADE": "BELÉM",
        }
    ])
    caminho = r"Y:\AUDITORIAS\1 - EMPRESA TESTE\2026\arquivo.xlsx"

    with patch(
        "app.services.buscador_empresa.read_excel",
        side_effect=[df_matriz, _df_municipio()],
    ):
        empresa = _buscador().buscar(caminho)

    assert empresa.cnpj == "37175085000159"
    assert empresa.ie == "151234567"


def test_erro_quando_caminho_nao_tem_codigo_da_empresa():
    caminho = r"Y:\pasta\sem\codigo\arquivo.xlsx"

    with patch(
        "app.services.buscador_empresa.read_excel",
        side_effect=[_df_matriz([]), _df_municipio()],
    ):
        with pytest.raises(ValueError, match="Não foi possível localizar o código"):
            _buscador().buscar(caminho)


def test_erro_quando_empresa_nao_existe_na_matriz():
    df_matriz = _df_matriz([
        {
            "COD_EMPRESA": 999,
            "NOME_EMPRESA": "OUTRA EMPRESA",
            "CNPJ": "11111111000111",
            "IE": "ISENTO",
            "ESTADO": "PA",
            "CIDADE": "BELÉM",
        }
    ])
    caminho = r"Y:\AUDITORIAS\410 - EMPRESA INEXISTENTE\2026\arquivo.xlsx"

    with patch(
        "app.services.buscador_empresa.read_excel",
        side_effect=[df_matriz, _df_municipio()],
    ):
        with pytest.raises(ValueError, match="Empresa 410 não encontrada"):
            _buscador().buscar(caminho)


def test_erro_quando_empresa_eh_de_outro_estado():
    df_matriz = _df_matriz([
        {
            "COD_EMPRESA": 410,
            "NOME_EMPRESA": "EMPRESA PAULISTA",
            "CNPJ": "22222222000122",
            "IE": "ISENTO",
            "ESTADO": "SP",
            "CIDADE": "SÃO PAULO",
        }
    ])
    caminho = r"Y:\AUDITORIAS\410 - EMPRESA PAULISTA\2026\arquivo.xlsx"

    with patch(
        "app.services.buscador_empresa.read_excel",
        side_effect=[df_matriz, _df_municipio()],
    ):
        with pytest.raises(ValueError, match="é do estado SP"):
            _buscador().buscar(caminho)


def test_uf_com_espacos_e_minusculas_ainda_eh_aceita_como_pa():
    """A matriz às vezes vem com 'pa', ' PA ', 'Pa'. O filtro é case-insensitive + strip."""
    df_matriz = _df_matriz([
        {
            "COD_EMPRESA": 1,
            "NOME_EMPRESA": "EMPRESA COM UF BAGUNÇADA",
            "CNPJ": "33333333000133",
            "IE": "ISENTO",
            "ESTADO": " pa ",
            "CIDADE": "BELÉM",
        }
    ])
    caminho = r"Y:\AUDITORIAS\1 - EMPRESA COM UF BAGUNÇADA\2026\arquivo.xlsx"

    with patch(
        "app.services.buscador_empresa.read_excel",
        side_effect=[df_matriz, _df_municipio()],
    ):
        empresa = _buscador().buscar(caminho)

    assert empresa.cod_empresa == 1
