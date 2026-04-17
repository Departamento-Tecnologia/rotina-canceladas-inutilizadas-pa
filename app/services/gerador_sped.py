from datetime import date, timedelta
from os.path import join

from app.models.competencia import Competencia

class GeradorSped:
    def __init__(self, empresa, diretorio):
        self.empresa = empresa
        self.diretorio = diretorio
        self.comp = Competencia()

    def _cabecalho(self):
        """
        Gera a linha |0000| do SPED com dados da empresa e datas.
        """

        hoje = date.today()
        ultimo_dia = hoje.replace(day=1) - timedelta(days=1)
        primeiro_dia = ultimo_dia.replace(day=1)

        dt_inicio = primeiro_dia.strftime("%d%m%Y")
        dt_fim = ultimo_dia.strftime("%d%m%Y")

        e = self.empresa
        return f"|0000|017|0|{dt_inicio}|{dt_fim}|{e.nome}|{e.cnpj}||{e.uf}|{e.ie}|{e.cod_municipio}|||A|1|"

    def gerar_sped(self, notas_canceladas_nfe, notas_canceladas_nfce, notas_inutilizadas_nfe, notas_inutilizadas_nfce):
        """
        Gera o arquivo SPED .txt com todas as notas.
        """

        nome_arquivo = f"SPED CANCELADAS E INUTILIZADAS PA {self.comp.mes_str()} {self.comp.ano_str()}.txt"
        caminho = join(self.diretorio, nome_arquivo)

        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(self._cabecalho() + "\n")

            todas_notas = [
                notas_canceladas_nfe,
                notas_canceladas_nfce,
                notas_inutilizadas_nfe,
                notas_inutilizadas_nfce,
            ]

            for lista in todas_notas:
                if lista:
                    for nota in lista:
                        arquivo.write(nota.linha_sped() + "\n")

            arquivo.write("k")

        return caminho

    def gerar_relatorio(self, notas_canceladas_nfe, notas_canceladas_nfce, notas_inutilizadas_nfe, notas_inutilizadas_nfce):
        """
        Gera o "Relatório_Tarefas.txt"
        """

        caminho = join(self.diretorio, "Relatorio_Tarefas.txt")

        movimentos = {
            "NFE SAIDA CANCELADA": notas_canceladas_nfe,
            "NFE INUTILIZADAS": notas_inutilizadas_nfe,
            "NFC-e CANCELADAS": notas_canceladas_nfce,
            "NFC-e INUTILIZADAS": notas_inutilizadas_nfce
        }

        e = self.empresa
        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(f"Empresa: {e.nome} | Código: {e.cod_empresa} | CNPJ: {e.cnpj}\n")

            for tipo, notas in movimentos.items():
                status = "MOVIMENTO" if notas else "SEM MOVIMENTO"
                arquivo.write(f"{tipo}: {status}\n")

        return caminho
