from datetime import date
from unittest.mock import patch

from app.models.competencia import Competencia

def test_competencia_mes_normal():
    """Em abril, competência fiscal é março do mesmo ano."""

    with patch("app.models.competencia.date") as mock_date:
        mock_date.today.return_value = date(2026, 4, 13)

        comp = Competencia()

        assert comp.mes == 3
        assert comp.ano == 2026
        assert comp.mes_atual == 4

def test_competencia_jan_volta_para_dez_ano_anterior():
    """Em janeiro, a competência fiscal é dezembro do ano anterior."""

    with patch("app.models.competencia.date") as mock_date:
        mock_date.today.return_value = date(2026, 1, 15)

        comp = Competencia()

        assert comp.mes == 12
        assert comp.ano == 2025
        assert comp.mes_atual == 1

def test_comp_metodos_str():
    """Os métodos _str retornam strings."""

    comp = Competencia()

    assert isinstance(comp.mes_str(), str)
    assert isinstance(comp.ano_str(), str)
    assert isinstance(comp.mes_atual_str(), str)
