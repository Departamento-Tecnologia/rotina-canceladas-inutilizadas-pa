from re import search, sub
from pandas import read_excel, merge, notnull

from app.models.empresa import Empresa

class BuscadorEmpresa:
    UF_ESCOPO = "PA"

    def __init__(self, arquivo_matriz, arquivo_cod_municipio):
        self.arquivo_matriz = arquivo_matriz
        self.arquivo_cod_municipio = arquivo_cod_municipio

    def buscar(self, caminho):
        """
        Busca os dados da empresa a partir do código no caminho da pasta.
        """

        df_matriz = read_excel(self.arquivo_matriz)
        df_municipio = read_excel(self.arquivo_cod_municipio)

        resultado = search(r"[\\/](\d+) -", caminho)
        if not resultado:
            raise ValueError(
                f"Não foi possível localizar o código da empresa no caminho: {caminho}\n"
                "É necessário que o nome da pasta esteja no formato padrão."
            )
        cod_empresa = int(resultado.group(1))

        # Verifica se a empresa existe antes de filtrar por UF
        empresa = df_matriz[df_matriz["COD_EMPRESA"] == cod_empresa]
        if empresa.empty:
            raise ValueError(
                f"Empresa {cod_empresa} não encontrada na planilha matriz."
            )

        # Verifica se a empresa é do estado do Pará
        uf_empresa = str(empresa["ESTADO"].iloc[0]).upper().strip()
        if uf_empresa != self.UF_ESCOPO:
            raise ValueError(
                f"Empresa {cod_empresa} é do estado {uf_empresa}.\n"
                f"Esta ferramenta só atende empresas do estado {self.UF_ESCOPO}"
            )

        df_matriz = df_matriz[df_matriz["ESTADO"].str.upper().str.strip() == self.UF_ESCOPO]

        df_municipio.rename(columns={"NOME CIDADE": "CIDADE"}, inplace=True)
        df_merge = merge(df_matriz, df_municipio, on="CIDADE", how="left")

        df_merge.dropna(subset="CIDADE", inplace=True)
        df_merge["COD. MUNICIPIO"] = df_merge["COD. MUNICIPIO"].astype(int)

        df_merge["CNPJ"] = df_merge["CNPJ"].apply(
            lambda x: sub(r"[./-]", "", str(x)) if notnull(x) else x
        )
        df_merge["IE"] = df_merge["IE"].apply(
            lambda x: sub(r"[./-]", "", str(x)) if notnull(x) else x
        )

        linha = df_merge[df_merge["COD_EMPRESA"] == cod_empresa]

        return Empresa(
            nome=linha["NOME_EMPRESA"].iloc[0],
            cnpj=linha["CNPJ"].iloc[0],
            ie=linha["IE"].iloc[0],
            uf=linha["ESTADO_x"].iloc[0],
            cod_municipio=linha["COD. MUNICIPIO"].iloc[0],
            cod_empresa=cod_empresa,
        )
