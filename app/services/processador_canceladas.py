from app.models.nota_fiscal import NotaFiscal

class ProcessadorCanceladas:
    def processar(self, df, modelo):
        """
        Filtra notas canceladas e retorna lista de NotaFiscal.

        modelo: "55"==(NFE) ou "65"==(NFCE)
        """

        if df is None or df.empty:
            return None

        df_canceladas = df[df["Situacao"] == "Cancelada"].copy()

        if df_canceladas.empty:
            return None

        notas = []
        for _, linha in df_canceladas.iterrows():
            nota = NotaFiscal(
                serie=linha["Serie"],
                numero=linha["Numero_nota"],
                modelo=modelo,
                situacao="02",
                chave=linha["Chave_nota"],
            )
            notas.append(nota)

        return notas
