from datetime import date

class Competencia:
    def __init__(self):
        data_atual = date.today()

        if data_atual.month > 1:
            self.mes = data_atual.month -1
            self.ano = data_atual.year

        else:
            self.mes = 12
            self.ano = data_atual.year - 1

        self.mes_atual = data_atual.month

    def mes_str(self):
        return str(self.mes)

    def ano_str(self):
        return str(self.ano)

    def mes_atual_str(self):
        return str(self.mes_atual)

