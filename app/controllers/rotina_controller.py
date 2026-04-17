from app.services.leitor_excel import LeitorExcel
from app.services.processador_canceladas import ProcessadorCanceladas
from app.services.processador_inutilizadas import ProcessadorInutilizadas
from app.services.gerador_sped import GeradorSped
from app.services.buscador_empresa import BuscadorEmpresa
from app.services.localizador_fonte_de_dados import LocalizadorFonteDeDados

DIRETORIO_MATRIZ = r"Y:\ARQUIVOS FISCAIS\00 - FONTE DADOS PBI DECLARAÇÕES\00 - LISTA EXEMPLO II"
ARQUIVO_COD_MUNICIPIO = r"Y:\FISCAL\3 - P.O.P\TABELA MATRIZ\CÓD. MUNICIPIO IBGE.xls"

CABEC_NFE_INU = ["Ano", "Modelo", "Série", "Número Inicial", "Número Final", "Protocolo", "Data/Hora", "Recebimento AN"]
CABEC_NFCE_INU = ["Modelo", "Série", "Número Inicial", "Número Final", "Protocolo", "Data|Hora"]


class RotinaController:
    def executar(self, nfe_sefaz, nfe_inutilizacao, nfce_sefaz,
                 nfce_inutilizacao, diretorio, modo="todos"):
        """
        Orquestra toda a rotina. Recebe os caminhos da View, processa tudo e retorna um dicionário com o resultado.
        Conforme o modo: 'todos', 'nfe' ou 'nfce'
        """

        # Empresa: extrai do primeiro caminho preenchido
        caminho_empresa = nfe_sefaz or nfce_sefaz
        arquivo_matriz = LocalizadorFonteDeDados(DIRETORIO_MATRIZ).localizar_mais_recente()
        buscador = BuscadorEmpresa(arquivo_matriz, ARQUIVO_COD_MUNICIPIO)
        empresa = buscador.buscar(caminho_empresa)

        leitor = LeitorExcel()
        proc_canceladas = ProcessadorCanceladas()
        proc_inutilizadas = ProcessadorInutilizadas()

        notas_nfe_can = notas_nfce_can = notas_nfe_inu = notas_nfce_inu = None

        if modo in ("todos", "nfe"):
            df_nfe = leitor.ler_canceladas(nfe_sefaz)
            notas_nfe_can = proc_canceladas.processar(df_nfe, modelo="55")

            df_nfe_inu = leitor.ler_inutilizadas(nfe_inutilizacao, CABEC_NFE_INU)
            notas_nfe_inu = proc_inutilizadas.processar(df_nfe_inu, modelo="55", coluna_data="Data/Hora")

        if modo in ("todos", "nfce"):
            df_nfce = leitor.ler_canceladas(nfce_sefaz)
            notas_nfce_can = proc_canceladas.processar(df_nfce, modelo="65")

            df_nfce_inu = leitor.ler_inutilizadas(nfce_inutilizacao, CABEC_NFCE_INU)
            notas_nfce_inu = proc_inutilizadas.processar(df_nfce_inu, modelo="65", coluna_data="Data|Hora")

        gerador = GeradorSped(empresa, diretorio)
        caminho_sped = gerador.gerar_sped(notas_nfe_can, notas_nfce_can, notas_nfe_inu, notas_nfce_inu)
        gerador.gerar_relatorio(notas_nfe_can, notas_nfce_can, notas_nfe_inu, notas_nfce_inu)

        return {
            "empresa": empresa,
            "caminho_sped": caminho_sped,
            "nfe_canceladas": notas_nfe_can is not None,
            "nfce_canceladas": notas_nfce_can is not None,
            "nfe_inutilizadas": notas_nfe_inu is not None,
            "nfce_inutilizadas": notas_nfce_inu is not None,
        }
