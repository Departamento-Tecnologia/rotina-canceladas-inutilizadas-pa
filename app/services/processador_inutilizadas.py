from app.models.nota_fiscal import NotaFiscal
from app.models.competencia import Competencia

class ProcessadorInutilizadas:
    def processar(self, df, modelo, coluna_data):
        """
        Filtra por competência e expande intervalos de numeração.

        modelo: "55"==(NFE) ou "65"==(NFCE)
        coluna_data: nome da coluna data ("Data/Hora ou "Data|Hora")
        """

        if df is None or df.empty:
            return None

        comp = Competencia()

        # Filtra pelo mês/ano da competência
        df_filtrado = df[
            (df[coluna_data].dt.month == comp.mes)
            & (df[coluna_data].dt.year == comp.ano)
        ]

        if df_filtrado.empty:
            return None

        notas = []
        for _, linha in df_filtrado.iterrows():
            numero_inicial = int(linha["Número Inicial"])
            numero_final = int(linha["Número Final"])
            serie = int(linha["Série"])

            for numero in range(numero_inicial, numero_final + 1):
                nota = NotaFiscal(
                    serie=serie,
                    numero=numero,
                    modelo=modelo,
                    situacao="05",
                )
                notas.append(nota)

        return notas if notas else None
