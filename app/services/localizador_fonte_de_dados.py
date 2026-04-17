from pathlib import Path
from re import match

class LocalizadorFonteDeDados:
    """
    Resolve o caminho do arquivo FISCAL_MATRIZ mais recente no diretório raiz.

    Estrutura esperada:
        <raiz>/<ANO|Pasta>/FISCAL_MATRIZ-{mes|MM}-{Ano|YYYY}.xlsx
    """

    PADRAO_ARQUIVO = r"^FISCAL_MATRIZ-(\d{2})-(\d{4})\.xlsx$"
    PADRAO_ANO = r"^\d{4}$"

    def __init__(self, diretorio_raiz):
        self.diretorio_raiz = Path(diretorio_raiz)

    def localizar_mais_recente(self):
        if not self.diretorio_raiz.is_dir():
            raise FileNotFoundError(
                f"Diretório da fonte de dados não encontrado: {self.diretorio_raiz}"
            )

        pastas_ano = sorted(
            (p for p in self.diretorio_raiz.iterdir()
             if p.is_dir() and match(self.PADRAO_ANO, p.name)),
             key=lambda p: int(p.name),
             reverse=True,
        )

        for pasta in pastas_ano:
            arquivo = self._arquivo_mais_recente_do_ano(pasta)
            if arquivo is not None:
                return arquivo

        raise FileNotFoundError(
            f"Nenhum arquivo FISCAL_MATRIZ encontrado em {self.diretorio_raiz}"
        )

    def _arquivo_mais_recente_do_ano(self, pasta_ano):
        candidatos = []
        for arquivo in pasta_ano.iterdir():
            if not arquivo.is_file():
                continue
            resultado = match(self.PADRAO_ARQUIVO, arquivo.name)
            if not resultado:
                continue
            mes, ano = int(resultado.group(1)), int(resultado.group(2))
            candidatos.append(((ano, mes), arquivo))

        if not candidatos:
            return None

        candidatos.sort(key=lambda item: item[0], reverse=True)
        return candidatos[0][1]
