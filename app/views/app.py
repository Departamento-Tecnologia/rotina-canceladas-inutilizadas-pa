import sys
import webbrowser
import customtkinter
from re import match
from pathlib import Path
from os.path import dirname
from tkinter import filedialog, messagebox

from app.controllers.rotina_controller import RotinaController
from app.services.validador_caminhos import ValidadorCaminhos

class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()
        customtkinter.set_appearance_mode("Dark")

        self._caminho_base = r"Y:\AUDITORIAS FISCAIS"
        VERSAO = "v1.2.0"

        self.title("Canceladas e Inutilizadas PA")
        self.geometry("550x575")
        self.resizable(False, False)

        # --- Título ---
        self.titulo_principal = customtkinter.CTkLabel(
            self, text="Dados Necessários",
            font=("", 14, "bold"),
            fg_color=("gray65", "gray18"),
            corner_radius=6,
            height=35
        )
        self.titulo_principal.pack(pady=(10, 5), padx=20, fill="x")

        # --- Seletor de modo ---
        self.modo_var = customtkinter.StringVar(value="todos")
        self._widgets_nfe: list = []
        self._widgets_nfce: list = []

        self.quadro_modo = customtkinter.CTkFrame(self, fg_color="transparent")
        self.quadro_modo.pack(pady=(0, 5), padx=20, fill="x")

        for texto, valor in [("Todos", "todos"), ("Apenas NF-e", "nfe"), ("Apenas NFC-e", "nfce")]:
            customtkinter.CTkRadioButton(
                self.quadro_modo, text=texto, value=valor,
                variable=self.modo_var, command=self._aplicar_modo,
                fg_color="#F58326", hover_color="#D96E1C"
            ).pack(side="left", expand=True)

        # --- Container de conteúdo ---
        self.quadro_conteudo = customtkinter.CTkFrame(self, fg_color=("gray80", "gray17"))
        self.quadro_conteudo.pack(pady=(5, 5), padx=15, fill="x")

        # --- NF-e ---
        self.quadro_nfe = customtkinter.CTkFrame(self.quadro_conteudo, fg_color="transparent")
        self.quadro_nfe.pack(pady=(15, 5), padx=20, fill="x")

        self.titulo_nfe = customtkinter.CTkLabel(
            self.quadro_nfe, text="NF-e", font=("", 13, "bold")
        )
        self.titulo_nfe.pack(anchor="w")

        self.quadro_nfe_campos = customtkinter.CTkFrame(self.quadro_nfe, fg_color=("gray70", "gray10"))
        self.quadro_nfe_campos.pack(fill="x", pady=(2, 0))

        self.campo_nfe_sefaz = self._criar_linha(
            self.quadro_nfe_campos, "Relatório SEFAZ", "Cole o caminho ou selecione um arquivo.",
            grupo=self._widgets_nfe,
        )
        self.campo_nfe_inutilizacao = self._criar_linha(
            self.quadro_nfe_campos, "Relatório Inutilização", "Cole o caminho ou selecione um arquivo.",
            grupo=self._widgets_nfe
        )

        # --- NFC-e ---
        self.quadro_nfce = customtkinter.CTkFrame(self.quadro_conteudo, fg_color="transparent")
        self.quadro_nfce.pack(pady=(10, 5), padx=20, fill="x")

        self.titulo_nfce = customtkinter.CTkLabel(
            self.quadro_nfce, text="NFC-e", font=("", 13, "bold")
        )
        self.titulo_nfce.pack(anchor="w")

        self.quadro_nfce_campos = customtkinter.CTkFrame(self.quadro_nfce, fg_color=("gray70", "gray10"))
        self.quadro_nfce_campos.pack(fill="x", pady=(2, 0))

        self.campo_nfce_sefaz = self._criar_linha(
            self.quadro_nfce_campos, "Relatório SEFAZ", "Cole o caminho ou selecione um arquivo.",
            grupo=self._widgets_nfce,
        )
        self.campo_nfce_inutilizacao = self._criar_linha(
            self.quadro_nfce_campos, "Relatório Inutilização", "Cole o caminho ou selecione um arquivo.",
            grupo=self._widgets_nfce,
        )

        # --- Onde Salvar ---
        self.quadro_salvar = customtkinter.CTkFrame(self.quadro_conteudo, fg_color="transparent")
        self.quadro_salvar.pack(pady=(10, 15), padx=20, fill="x")

        self.titulo_salvar = customtkinter.CTkLabel(
            self.quadro_salvar, text="Onde Salvar", font=("", 13, "bold")
        )
        self.titulo_salvar.pack(anchor="w")

        self.quadro_salvar_campos = customtkinter.CTkFrame(self.quadro_salvar, fg_color=("gray70", "gray10"))
        self.quadro_salvar_campos.pack(fill="x", pady=(2, 0))

        self.campo_diretorio = self._criar_linha(
            self.quadro_salvar_campos, "Diretório", "Cole o caminho ou selecione um arquivo.", somente_pasta=True
        )

        # --- Botão Iniciar ---
        self.botao_iniciar = customtkinter.CTkButton(
            self, text="Iniciar", width=120, command=self.iniciar, fg_color="#F58326", hover_color="#D96E1C", font=("", 12, "bold")
        )
        self.botao_iniciar.pack(pady=20)

        # --- Rodapé ---
        self.quadro_rodape = customtkinter.CTkFrame(self, fg_color="transparent")
        self.quadro_rodape.pack(side="bottom", fill="x", padx=10, pady=(0, 8))

        self.botao_ajuda = customtkinter.CTkButton(
            self.quadro_rodape, text="?", width=30, height=30,
            corner_radius=15, command=self.abrir_ajuda,
            fg_color="#F58326", hover_color="#D96E1C"
        )
        self.botao_ajuda.pack(side="left")

        self.rotulo_versao = customtkinter.CTkLabel(
            self.quadro_rodape, text=f"{VERSAO} | Dep. Tecnologia e Inovação",
            font=("", 11), text_color="gray"
        )
        self.rotulo_versao.pack(side="right")

    def abrir_ajuda(self):
        if getattr(sys, "frozen", False):
            raiz = Path(sys._MEIPASS) / "app"
        else:
            raiz = Path(__file__).resolve().parent.parent
        caminho_manual = raiz / "resources" / "help" / "manual_instrucao.html"
        if not caminho_manual.exists():
            messagebox.showerror("Erro", "Manual de instruções não encontrado.")
            return
        webbrowser.open(caminho_manual.as_uri())

    def _criar_linha(self, pai, rotulo_texto, placeholder="", somente_pasta=False, grupo=None):
        linha = customtkinter.CTkFrame(pai, fg_color="transparent")
        linha.pack(fill="x", padx=10, pady=10)

        rotulo = customtkinter.CTkLabel(linha, text=rotulo_texto, width=150, anchor="w")
        rotulo.pack(side="left")

        campo = customtkinter.CTkEntry(linha, placeholder_text=placeholder)
        campo.pack(side="left", expand=True, fill="x", padx=(5, 5))

        botao = customtkinter.CTkButton(
            linha, text="📂", width=35, height=28,
            font=("Segoe UI Emoji", 14),
            command=lambda: self._selecionar(campo, somente_pasta),
            fg_color="#F58326", hover_color="#D96E1C"
        )
        botao.pack(side="right")

        if grupo is not None:
            grupo.extend([campo, botao])

        return campo

    def _selecionar(self, campo, somente_pasta):
        if somente_pasta:
            caminho = filedialog.askdirectory(initialdir=self._caminho_base)
        else:
            caminho = filedialog.askopenfilename(
                filetypes=[("Planilhas Excel", "*.xlsx")],
                initialdir=self._caminho_base,
            )
        if caminho:
            campo.delete(0, "end")
            campo.insert(0, caminho)
            self._caminho_base = self._extrair_base_caminho(caminho)

    def _extrair_base_caminho(self, caminho):

        partes = Path(caminho).parts
        for i in range(len(partes) - 1):
            pasta_empresa = match(r"^\d+ - ", partes[i])
            pasta_ano = match(r"^\d{4}$", partes[i + 1])

            if pasta_empresa and pasta_ano:
                return str(Path(*partes[: i + 2]))
        return dirname(caminho)

    def _aplicar_modo(self):
        modo = self.modo_var.get()

        self.quadro_nfe.pack_forget()
        self.quadro_nfce.pack_forget()

        if modo in ("todos", "nfe"):
            self.quadro_nfe.pack(
                pady=(15, 5), padx=20, fill="x",
                before=self.quadro_salvar,
            )

        if modo in ("todos", "nfce"):
            self.quadro_nfce.pack(
                pady=(10, 5), padx=20, fill="x",
                before=self.quadro_salvar,
            )

    def iniciar(self):
        modo = self.modo_var.get()

        dados = {
            "nfe_sefaz": self.campo_nfe_sefaz.get().strip(),
            "nfe_inutilizacao": self.campo_nfe_inutilizacao.get().strip(),
            "nfce_sefaz": self.campo_nfce_sefaz.get().strip(),
            "nfce_inutilizacao": self.campo_nfce_inutilizacao.get().strip(),
            "diretorio": self.campo_diretorio.get().strip(),
        }

        # Ignora campos do modelo não selecionados
        if modo == "nfe":
            dados["nfce_sefaz"] = ""
            dados["nfce_inutilizacao"] = ""

        if modo == "nfce":
            dados["nfe_sefaz"] = ""
            dados["nfe_inutilizacao"] = ""

        # Validação de preenchimento por modo
        obrigatorios = {"diretorio"}
        if modo in ("todos", "nfe"):
            obrigatorios.update({"nfe_sefaz", "nfe_inutilizacao"})

        if modo in ("todos", "nfce"):
            obrigatorios.update({"nfce_sefaz", "nfce_inutilizacao"})

        if not all(dados[c] for c in obrigatorios):
            messagebox.showerror("Atenção", "Preencha todos os campos antes de iniciar.")
            return

        erros = ValidadorCaminhos(modo=modo).validar(dados)
        if erros:
            mensagem = "Verifique os caminhos informados:\n\n" + "\n".join(f"• {e}" for e in erros)
            messagebox.showwarning("Caminhos inválidos", mensagem)
            return

        try:
            controller = RotinaController()
            resultado = controller.executar(**dados, modo=modo)

            empresa = resultado["empresa"]
            mensagem = (
                f"Empresa: {empresa.nome}\n"
                f"CNPJ: {empresa.cnpj}\n\n"
                f"NFe Canceladas: {'MOVIMENTO' if resultado['nfe_canceladas'] else 'SEM MOVIMENTO'}\n"
                f"NFe Inutilizadas: {'MOVIMENTO' if resultado['nfe_inutilizadas'] else 'SEM MOVIMENTO'}\n"
                f"NFCe Canceladas: {'MOVIMENTO' if resultado['nfce_canceladas'] else 'SEM MOVIMENTO'}\n"
                f"NFCe Inutilizadas: {'MOVIMENTO' if resultado['nfce_inutilizadas'] else 'SEM MOVIMENTO'}\n\n"
                f"Arquivo salvo em:\n{resultado['caminho_sped']}"
            )
            messagebox.showinfo("Rotina Concluída", mensagem)

        except Exception as erro:
            messagebox.showerror("Erro", f"Ocorreu um erro:\n\n{erro}")

if __name__ == "__main__":
    app = App()
    app.mainloop()
