class NotaFiscal:
    def __init__(self, serie, numero, modelo, situacao, chave=None):
        self.serie = serie
        self.numero = numero
        self.modelo = modelo
        self.situacao = situacao
        self.chave = chave

    def linha_sped(self):
        chv = self.chave if self.chave else ""
        return f"|C100|1|0||{self.modelo}|{self.situacao}|{self.serie}|{self.numero}|{chv}|||||||||||||||||||||"
