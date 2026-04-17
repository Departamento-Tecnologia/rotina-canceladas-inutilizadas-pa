from pandas import read_excel

class LeitorExcel:
    def ler_canceladas(self, caminho):
        """Lê o Excel da SEFAZ e retorna o DataFrame"""
        df = read_excel(caminho)
        if df.empty:
            return None
        return df

    def ler_inutilizadas(self, caminho, cabec_esperado):
        """Lê o Excel de inutilização, encontrando o cabeçalho correto."""
        df = read_excel(caminho)
        if df.empty:
            return None

        if list(df.columns) != cabec_esperado:
            cabecalho = None
            for i, row in df.iterrows():
                if all(item in row.values for item in cabec_esperado):
                    cabecalho = i
                    break

            if cabecalho is not None and cabecalho >= 0:
                df = read_excel(caminho, skiprows=cabecalho + 1)
                df = df.dropna(axis=1, how='all')

            else:
                raise ValueError("Não foi possível identificar o cabeçalho do arquivo.")

        df = df[df.isnull().sum(axis=1) < 2]
        return df
