from app.models.nota_fiscal import NotaFiscal

def test_nota_cancelada_gera_sped_com_chave():
    nota = NotaFiscal(
        serie=1, numero=1234, modelo="55", situacao="02",
        chave="35260712345678000190550010000012341000000001"
    )

    linha = nota.linha_sped()

    assert "|55|02|1|1234|35260712345678000190550010000012341000000001|" in linha

    def test_nota_inutilizada_gera_sped_sem_chave():
        nota = NotaFiscal(serie=1, numero= 5678, modelo="65", situacao="05"),

        linha = nota.linha_sped()

        assert "|65|05|1|5678||" in linha
    assert linha.count("|") > 10  # formato SPED tem muitos pipes
