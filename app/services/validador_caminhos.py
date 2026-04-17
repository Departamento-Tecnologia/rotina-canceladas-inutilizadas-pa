from pathlib import Path
from app.models.competencia import Competencia

class ValidadorCaminhos:
    """
    Valida se os caminhos informados pelo usuário correspondem às pastas esperadas.
    """

    def __init__(self, competencia: Competencia | None = None, modo: str = "todos"):
        competencia = competencia or Competencia()
        self.mes_ano = f"{competencia.mes:02d} {competencia.ano}"
        self.modo = modo

    def validar(self, dados: dict) -> list[str]:
        erros: list[str] = []

        if self.modo in ("todos", "nfe"):
            self._validar_sefaz(
                dados.get("nfe_sefaz", ""),
                sufixos_pasta=("NFE SAIDA", "NFE SAÍDA"),
                rotulo="NF-e • Relatório SEFAZ",
                erros=erros,
            )
            self._validar_inutilizacao(
                dados.get("nfe_inutilizacao", ""),
                rotulo="NF-e • Relatório Inutilização",
                erros=erros,
            )

        if self.modo in ("todos", "nfce"):
            self._validar_sefaz(
                dados.get("nfce_sefaz", ""),
                sufixos_pasta=("NFCE",),
                rotulo="NFC-e • Relatório SEFAZ",
                erros=erros,
            )
            self._validar_inutilizacao(
                dados.get("nfce_inutilizacao", ""),
                rotulo="NFC-e • Relatório Inutilização",
                erros=erros,
            )

        self._validar_diretorio_saida(
            dados.get("diretorio", ""),
            rotulo="Onde Salvar • Diretório",
            erros=erros,
        )

        return erros

    def _validar_sefaz(
            self,
            caminho: str,
            sufixos_pasta: tuple[str, ...],
            rotulo: str,
            erros: list[str],
    ) -> None:

        if not caminho:
            return

        p = Path(caminho)
        pasta_pai = p.parent.name.upper()

        if not any(pasta_pai.endswith(s) for s in sufixos_pasta):
            opcoes = " ou ".join(sufixos_pasta)
            erros.append(
                f"{rotulo}: o arquivo deve estar dentro da pasta '{opcoes}' "
                f"(atual: '{p.parent.name}')."
            )

        if self.mes_ano not in p.stem:
            erros.append(
                f"{rotulo}: o nome do arquivo deve conter a competência "
                f"'{self.mes_ano}' (atual: '{p.name}')."
            )

    def _validar_inutilizacao(self, caminho: str, rotulo: str, erros: list[str]) -> None:
        if not caminho:
            return

        p = Path(caminho)
        partes = [parte.upper() for parte in p.parts]

        if "SEQUENCIAL" not in partes:
            erros.append(
                f"{rotulo}: O caminho deve estar dentro da pasta 'SEQUENCIAL'."
            )

        if p.parent.name != self.mes_ano:
            erros.append(
                f"{rotulo}: O arquivo deve estar na pasta da competência.\n"
                f"'{self.mes_ano}' (Atual: '{p.parent.name}')"
            )

    def _validar_diretorio_saida(self, caminho: str, rotulo: str, erros: list[str]) -> None:
        if not caminho:
            return

        p = Path(caminho)
        partes = [parte.upper() for parte in p.parts]

        if "SEQUENCIAL" not in partes:
            erros.append(
                f"{rotulo}: O diretório deve estar dentro da pasta 'SEQUENCIAL'."
            )

        if p.name != self.mes_ano:
            erros.append(
                f"{rotulo}: O diretório deve ser a pasta da competência "
                f"'{self.mes_ano}' (atual: '{p.name}')."
            )
