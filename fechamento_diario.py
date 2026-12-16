import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from models import Motoboy, MotoboyExtra
from database import salvar_fechamentos, consultar_historico_dia, consultar_semanal_fixos, CadastroMotoboy
from printer import imprimir_folha
from reports import gerar_relatorio_diario_tipo, gerar_relatorio_semanal_fixos, agrupar_resumo_semanal

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

FIXOS_PADRAO = ["",]
TAXA_PADRAO = "5.50"
DIARIA_PADRAO = "50.00"


class AppFolhaMotoboy(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.cadastro = CadastroMotoboy()

        self.title("Sistema de Fechamento Diário - Motoboys")
        self.geometry("920x650")

        self.linhas_fixos = []
        self.linhas_extras = []
        self.valores_travados = True

        # --- TOPO: Cabeçalho, Cadeado e Data ---
        self.frame_topo = ctk.CTkFrame(self)
        self.frame_topo.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(
            self.frame_topo,
            text="FECHAMENTO DIÁRIO DE ENTREGAS",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="left", padx=15, pady=12)

        self.entry_data = ctk.CTkEntry(self.frame_topo, width=120, justify="center")
        self.entry_data.insert(0, datetime.now().strftime("%d-%m-%Y"))
        self.entry_data.pack(side="right", padx=(5, 15), pady=12)

        ctk.CTkLabel(self.frame_topo, text="Data:").pack(side="right", padx=5, pady=12)

        self.btn_cadeado = ctk.CTkButton(
            self.frame_topo,
            text="🔒 Valores Travados",
            width=155,
            fg_color="#b83232",
            hover_color="#8f2424",
            command=self.alternar_trava_valores
        )
        self.btn_cadeado.pack(side="right", padx=(5, 15), pady=12)

        # --- CENTRO: Abas ---
        self.abas = ctk.CTkTabview(self)
        self.abas.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        self.aba_fixos = self.abas.add("Motoboys Fixos")
        self.aba_extras = self.abas.add("Motoboys Extras")
        self.aba_historico = self.abas.add("Histórico / Semanal")

        self.montar_aba_fixos()
        self.montar_aba_extras()
        self.montar_aba_historico()

    # ==========================================================
    # ABA 1: MOTOBOYS FIXOS
    # ==========================================================
    def montar_aba_fixos(self):
        topo_fixos = ctk.CTkFrame(self.aba_fixos, fg_color="transparent")
        topo_fixos.pack(fill="x", padx=10, pady=(5, 0))

        ctk.CTkButton(
            topo_fixos, text="+ Adicionar Motoboy Fixo", width=190,
            command=lambda: self.adicionar_linha_fixo("")
        ).pack(side="left")

        self.scroll_fixos = ctk.CTkScrollableFrame(self.aba_fixos)
        self.scroll_fixos.pack(fill="both", expand=True, padx=10, pady=10)

        frame_cab = ctk.CTkFrame(self.scroll_fixos, fg_color="transparent")
        frame_cab.pack(fill="x", pady=(0, 6))

        cabecalhos = ["Motoboy", "Taxa (R$)", "Entregas", "KM Total", "Total (R$)", ""]
        larguras = [220, 110, 110, 110, 130, 36]

        for texto, largura in zip(cabecalhos, larguras):
            ctk.CTkLabel(
                frame_cab, text=texto, width=largura,
                font=ctk.CTkFont(weight="bold")
            ).pack(side="left", padx=5)


        fixos_salvos = self.cadastro.listar("fixo")

        if fixos_salvos:
            for nome in fixos_salvos:
                self.adicionar_linha_fixo(nome)
        else:
            self.adicionar_linha_fixo()

        # --- Rodapé exclusivo da aba Fixos ---
        rodape_fixos = ctk.CTkFrame(self.aba_fixos)
        rodape_fixos.pack(fill="x", padx=10, pady=(0, 8))

        ctk.CTkButton(
            rodape_fixos, text="Salvar e Imprimir Fixos", width=220,
            fg_color="#2e7d32", hover_color="#1b5e20",
            font=ctk.CTkFont(weight="bold"),
            command=self.acao_salvar_e_imprimir_fixos
        ).pack(side="right", padx=10, pady=10)

        ctk.CTkButton(
            rodape_fixos, text="Atualizar Entregas", width=160,
            fg_color="#d97706", hover_color="#b45309",
            font=ctk.CTkFont(weight="bold"),
            command=self.acao_atualizar_fixos
        ).pack(side="left", padx=10, pady=10)

    def adicionar_linha_fixo(self, nome_inicial=""):
        frame_linha = ctk.CTkFrame(self.scroll_fixos, fg_color="transparent")
        frame_linha.pack(fill="x", pady=3)

        ent_nome = ctk.CTkEntry(frame_linha, width=220, placeholder_text="Nome do fixo")

        if nome_inicial:
            ent_nome.insert(0, nome_inicial)

        ent_nome.pack(side="left", padx=5)

        ent_taxa = ctk.CTkEntry(frame_linha, width=110, justify="center")
        ent_taxa.insert(0, TAXA_PADRAO)

        if self.valores_travados:
            ent_taxa.configure(state="disabled")

        ent_taxa.pack(side="left", padx=5)

        ent_entregas = ctk.CTkEntry(frame_linha, width=110, justify="center", placeholder_text="0")
        ent_entregas.pack(side="left", padx=5)

        ent_km = ctk.CTkEntry(frame_linha, width=110, justify="center", placeholder_text="0")
        ent_km.pack(side="left", padx=5)

        lbl_total = ctk.CTkLabel(
            frame_linha, text="R$ 0,00", width=130,
            font=ctk.CTkFont(weight="bold")
        )
        lbl_total.pack(side="left", padx=5)

        registro_widgets = {
            "frame": frame_linha,
            "nome": ent_nome,
            "taxa": ent_taxa,
            "entregas": ent_entregas,
            "km": ent_km,
            "lbl_total": lbl_total
        }

        btn_remover = ctk.CTkButton(
            frame_linha, text="X", width=36,
            fg_color="#b83232", hover_color="#8f2424",
            command=lambda r=registro_widgets: self.remover_linha(r, self.linhas_fixos)
        )
        btn_remover.pack(side="left", padx=5)

        self.linhas_fixos.append(registro_widgets)

        ent_taxa.bind("<KeyRelease>", lambda e, r=registro_widgets: self.calcular_linha_fixo(r))
        ent_entregas.bind("<KeyRelease>", lambda e, r=registro_widgets: self.calcular_linha_fixo(r))

    def calcular_linha_fixo(self, widgets):
        try:
            taxa = float(widgets["taxa"].get().replace(",", ".") or 0)
            entregas = int(widgets["entregas"].get() or 0)
            total = taxa * entregas
            widgets["lbl_total"].configure(text=f"R$ {total:,.2f}".replace(".", ","))
        except ValueError:
            widgets["lbl_total"].configure(text="Erro")

    def _sincronizar_lista_tela(self, lista_widgets, tipo):
        nomes = [w["nome"].get().strip() for w in lista_widgets if w["nome"].get().strip()]
        self.cadastro.sincronizar(nomes, tipo)

    # ==========================================================
    # ABA 2: MOTOBOYS EXTRAS
    # ==========================================================
    def montar_aba_extras(self):
        topo_extras = ctk.CTkFrame(self.aba_extras, fg_color="transparent")
        topo_extras.pack(fill="x", padx=10, pady=(5, 0))

        ctk.CTkButton(
            topo_extras, text="+ Adicionar Motoboy Extra", width=190,
            command=self.adicionar_linha_extra
        ).pack(side="left")

        self.scroll_extras = ctk.CTkScrollableFrame(self.aba_extras)
        self.scroll_extras.pack(fill="both", expand=True, padx=10, pady=10)

        frame_cab = ctk.CTkFrame(self.scroll_extras, fg_color="transparent")
        frame_cab.pack(fill="x", pady=(0, 6))

        cabecalhos = ["Motoboy", "Taxa (R$)", "Entregas", "Diária (R$)", "Total (R$)", ""]
        larguras = [220, 110, 110, 110, 130, 36]

        for texto, largura in zip(cabecalhos, larguras):
            ctk.CTkLabel(
                frame_cab, text=texto, width=largura,
                font=ctk.CTkFont(weight="bold")
            ).pack(side="left", padx=5)

        extras_salvos = self.cadastro.listar("extra")

        if extras_salvos:
            for nome in extras_salvos:
                self.adicionar_linha_extra(nome)
        else:
            self.adicionar_linha_extra()
            self.adicionar_linha_extra()

        # --- Rodapé exclusivo da aba Extras ---
        rodape_extras = ctk.CTkFrame(self.aba_extras)
        rodape_extras.pack(fill="x", padx=10, pady=(0, 8))

        ctk.CTkButton(
            rodape_extras, text="Salvar e Imprimir Extras", width=220,
            fg_color="#2e7d32", hover_color="#1b5e20",
            font=ctk.CTkFont(weight="bold"),
            command=self.acao_salvar_e_imprimir_extras
        ).pack(side="right", padx=10, pady=10)

        ctk.CTkButton(
            rodape_extras, text="Atualizar Entregas", width=160,
            fg_color="#d97706", hover_color="#b45309",
            font=ctk.CTkFont(weight="bold"),
            command=self.acao_atualizar_extras
        ).pack(side="left", padx=10, pady=10)

    def adicionar_linha_extra(self, nome_inicial=""):
        frame_linha = ctk.CTkFrame(self.scroll_extras, fg_color="transparent")
        frame_linha.pack(fill="x", pady=3)

        ent_nome = ctk.CTkEntry(frame_linha, width=220, placeholder_text="Nome do extra")

        if nome_inicial:
            ent_nome.insert(0, nome_inicial)
        ent_nome.pack(side="left", padx=5)

        ent_taxa = ctk.CTkEntry(frame_linha, width=110, justify="center")
        ent_taxa.insert(0, TAXA_PADRAO)
        if self.valores_travados:
            ent_taxa.configure(state="disabled")
        ent_taxa.pack(side="left", padx=5)

        ent_entregas = ctk.CTkEntry(frame_linha, width=110, justify="center", placeholder_text="0")
        ent_entregas.pack(side="left", padx=5)

        ent_diaria = ctk.CTkEntry(frame_linha, width=110, justify="center")
        ent_diaria.insert(0, DIARIA_PADRAO)
        if self.valores_travados:
            ent_diaria.configure(state="disabled")
        ent_diaria.pack(side="left", padx=5)

        lbl_total = ctk.CTkLabel(
            frame_linha, text="R$ 0,00", width=130,
            font=ctk.CTkFont(weight="bold")
        )
        lbl_total.pack(side="left", padx=5)

        registro_widgets = {
            "frame": frame_linha,
            "nome": ent_nome,
            "taxa": ent_taxa,
            "entregas": ent_entregas,
            "diaria": ent_diaria,
            "lbl_total": lbl_total
        }

        btn_remover = ctk.CTkButton(
            frame_linha, text="X", width=36,
            fg_color="#b83232", hover_color="#8f2424",
            command=lambda r=registro_widgets: self.remover_linha(r, self.linhas_extras)
        )
        btn_remover.pack(side="left", padx=5)

        self.linhas_extras.append(registro_widgets)

        for campo in (ent_taxa, ent_entregas, ent_diaria):
            campo.bind("<KeyRelease>", lambda e, r=registro_widgets: self.calcular_linha_extra(r))

    def calcular_linha_extra(self, widgets):
        try:
            diaria = float(widgets["diaria"].get().replace(",", ".") or 0)
            taxa = float(widgets["taxa"].get().replace(",", ".") or 0)
            entregas = int(widgets["entregas"].get() or 0)

            if entregas <= 0:
                total = 0.0
            else:
                total = diaria + (taxa * entregas)

            widgets["lbl_total"].configure(text=f"R$ {total:,.2f}".replace(".", ","))
        except ValueError:
            widgets["lbl_total"].configure(text="Erro")

    def remover_linha(self, widgets, lista_destino):
        nome = widgets["nome"].get().strip()
        tipo_label = "fixo" if lista_destino is self.linhas_fixos else "extra"
        identificacao = f"'{nome}'" if nome else "esta linha em branco"

        confirmar = messagebox.askyesno(
            "Confirmar Exclusão",
            f"Deseja realmente remover o motoboy {tipo_label} {identificacao}?"
        )
        if not confirmar:
            return

        widgets["frame"].destroy()
        if widgets in lista_destino:
            lista_destino.remove(widgets)

        tipo = "fixo" if lista_destino is self.linhas_fixos else "extra"
        self._sincronizar_lista_tela(lista_destino, tipo)

    def alternar_trava_valores(self):
        self.valores_travados = not self.valores_travados

        if self.valores_travados:
            novo_estado = "disabled"
            self.btn_cadeado.configure(
                text="🔒 Valores Travados",
                fg_color="#b83232",
                hover_color="#8f2424"
            )
        else:
            novo_estado = "normal"
            self.btn_cadeado.configure(
                text="🔓 Valores Liberados",
                fg_color="#2e7d32",
                hover_color="#1b5e20"
            )

        for w in self.linhas_fixos:
            w["taxa"].configure(state=novo_estado)

        for w in self.linhas_extras:
            w["taxa"].configure(state=novo_estado)
            w["diaria"].configure(state=novo_estado)

    # ==========================================================
    # AÇÕES SEPARADAS: FIXOS E EXTRAS (SALVAR / EXCEL / IMPRIMIR)
    # ==========================================================
    def _gravar_fixos_no_banco(self, data):
        self._sincronizar_lista_tela(self.linhas_fixos, "fixo")
        salvos = 0
        for w in self.linhas_fixos:
            nome = w["nome"].get().strip()
            entregas_txt = w["entregas"].get().strip()

            if nome and entregas_txt:
                taxa = float(w["taxa"].get().replace(",", "."))
                entregas = int(entregas_txt)
                km = float(w["km"].get().replace(",", ".") or 0)

                mb = Motoboy(nome, data, taxa, entregas, km)
                salvar_fechamentos(mb.enviar_dicionario())
                salvos += 1
        return salvos

    def _gravar_extras_no_banco(self, data):
        self._sincronizar_lista_tela(self.linhas_extras, "extra")
        salvos = 0
        for w in self.linhas_extras:
            nome = w["nome"].get().strip()
            entregas_txt = w["entregas"].get().strip()

            if nome and entregas_txt:
                taxa = float(w["taxa"].get().replace(",", "."))
                entregas = int(entregas_txt)
                diaria = float(w["diaria"].get().replace(",", ".") or 0)

                mb_extra = MotoboyExtra(nome, data, taxa, entregas, diaria)
                salvar_fechamentos(mb_extra.enviar_dicionario())
                salvos += 1
        return salvos

    def acao_salvar_fixos(self):
        data = self.entry_data.get().strip()
        if not data:
            messagebox.showwarning("Aviso", "Informe a data do fechamento.")
            return
        try:
            salvos = self._gravar_fixos_no_banco(data)
            if salvos > 0:
                messagebox.showinfo("Sucesso", f"{salvos} motoboy(s) fixo(s) salvo(s) no banco!")
            else:
                messagebox.showwarning("Aviso", "Preencha as entregas de pelo menos um motoboy fixo.")
        except ValueError:
            messagebox.showerror("Erro de Digitação", "Verifique se Taxa, Entregas e KM contêm apenas números válidos.")

    def acao_excel_fixos(self):
        data = self.entry_data.get().strip()
        arquivo = gerar_relatorio_diario_tipo(data, "fixo")
        if arquivo:
            messagebox.showinfo("Excel Gerado", f"Planilha dos fixos salva:\n{arquivo}")
        else:
            messagebox.showwarning("Sem Dados", f"Nenhum fixo salvo para {data}.\nClique em 'Salvar Fixos' primeiro.")

    def acao_salvar_e_imprimir_fixos(self):
        """Ação completa em 1 clique: salva os fixos, gera a planilha e envia para impressão."""
        data = self.entry_data.get().strip()
        if not data:
            messagebox.showwarning("Aviso", "Informe a data do fechamento.")
            return
        try:
            self._gravar_fixos_no_banco(data)
            enviado = imprimir_folha(data, "fixo")
            if enviado:
                messagebox.showinfo("Concluído", f"Folha dos FIXOS ({data}) salva, gerada e enviada para impressão!")
            else:
                messagebox.showwarning("Sem Dados", "Preencha as entregas de pelo menos um motoboy fixo.")
        except ValueError:
            messagebox.showerror("Erro de Digitação", "Verifique os valores numéricos antes de imprimir.")

    def acao_salvar_extras(self):
        data = self.entry_data.get().strip()
        if not data:
            messagebox.showwarning("Aviso", "Informe a data do fechamento.")
            return
        try:
            salvos = self._gravar_extras_no_banco(data)
            if salvos > 0:
                messagebox.showinfo("Sucesso", f"{salvos} motoboy(s) extra(s) salvo(s) no banco!")
            else:
                messagebox.showwarning("Aviso", "Preencha nome e entregas de pelo menos um motoboy extra.")
        except ValueError:
            messagebox.showerror("Erro de Digitação", "Verifique se Taxa, Entregas e Diária contêm apenas números válidos.")

    def acao_excel_extras(self):
        data = self.entry_data.get().strip()
        arquivo = gerar_relatorio_diario_tipo(data, "extra")
        if arquivo:
            messagebox.showinfo("Excel Gerado", f"Planilha dos extras salva:\n{arquivo}")
        else:
            messagebox.showwarning("Sem Dados", f"Nenhum extra salvo para {data}.\nClique em 'Salvar Extras' primeiro.")

    def acao_salvar_e_imprimir_extras(self):
        """Ação completa em 1 clique: salva os extras, gera a planilha e envia para impressão."""
        data = self.entry_data.get().strip()
        if not data:
            messagebox.showwarning("Aviso", "Informe a data do fechamento.")
            return
        try:
            self._gravar_extras_no_banco(data)
            enviado = imprimir_folha(data, "extra")
            if enviado:
                messagebox.showinfo("Concluído", f"Folha dos EXTRAS ({data}) salva, gerada e enviada para impressão!")
            else:
                messagebox.showwarning("Sem Dados", "Preencha nome e entregas de pelo menos um motoboy extra.")
        except ValueError:
            messagebox.showerror("Erro de Digitação", "Verifique os valores numéricos antes de imprimir.")

    # ==========================================================
    # ABA 3: HISTÓRICO DIÁRIO E FECHAMENTO SEMANAL (SEM RODAPÉ)
    # ==========================================================
    def montar_aba_historico(self):
        frame_dia = ctk.CTkFrame(self.aba_historico)
        frame_dia.pack(fill="x", padx=10, pady=(10, 5))

        ctk.CTkLabel(
            frame_dia, text="Consulta Diária:",
            font=ctk.CTkFont(weight="bold")
        ).pack(side="left", padx=(12, 6), pady=10)

        self.ent_busca_dia = ctk.CTkEntry(frame_dia, width=115, justify="center")
        self.ent_busca_dia.insert(0, datetime.now().strftime("%d-%m-%Y"))
        self.ent_busca_dia.pack(side="left", padx=5, pady=10)

        ctk.CTkButton(
            frame_dia, text="Buscar Dia", width=120,
            command=self.acao_buscar_dia
        ).pack(side="left", padx=8, pady=10)

        ctk.CTkButton(
            frame_dia, text="Imprimir Fixos", width=130,
            fg_color="#455a64", hover_color="#263238",
            command=lambda: self.acao_imprimir_dia_historico("fixo")
        ).pack(side="left", padx=(12, 5), pady=10)

        ctk.CTkButton(
            frame_dia, text="Imprimir Extras", width=130,
            fg_color="#455a64", hover_color="#263238",
            command=lambda: self.acao_imprimir_dia_historico("extra")
        ).pack(side="left", padx=5, pady=10)

        frame_sem = ctk.CTkFrame(self.aba_historico)
        frame_sem.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(
            frame_sem, text="Semanal Fixos — De:",
            font=ctk.CTkFont(weight="bold")
        ).pack(side="left", padx=(12, 6), pady=10)

        self.ent_sem_inicio = ctk.CTkEntry(frame_sem, width=110, justify="center", placeholder_text="DD-MM-AAAA")
        self.ent_sem_inicio.pack(side="left", padx=4, pady=10)

        ctk.CTkLabel(frame_sem, text="Até:").pack(side="left", padx=4, pady=10)

        self.ent_sem_fim = ctk.CTkEntry(frame_sem, width=110, justify="center", placeholder_text="DD-MM-AAAA")
        self.ent_sem_fim.pack(side="left", padx=4, pady=10)

        ctk.CTkButton(
            frame_sem, text="Ver Semanal", width=120,
            command=self.acao_ver_semanal
        ).pack(side="left", padx=(10, 5), pady=10)

        ctk.CTkButton(
            frame_sem, text="Exportar Excel Semanal", width=175,
            fg_color="#2e7d32", hover_color="#1b5e20",
            command=self.acao_exportar_semanal
        ).pack(side="left", padx=5, pady=10)

        self.txt_historico = ctk.CTkTextbox(
            self.aba_historico,
            font=ctk.CTkFont(family="Courier New", size=13)
        )
        self.txt_historico.pack(fill="both", expand=True, padx=10, pady=10)
        self.txt_historico.configure(state="disabled")

    def escrever_resultado_historico(self, texto):
        self.txt_historico.configure(state="normal")
        self.txt_historico.delete("1.0", "end")
        self.txt_historico.insert("1.0", texto)
        self.txt_historico.configure(state="disabled")

    def acao_buscar_dia(self):
        data_busca = self.ent_busca_dia.get().strip()
        registros = consultar_historico_dia(data_busca)

        if not registros:
            self.escrever_resultado_historico(f"Nenhum fechamento encontrado para a data {data_busca}.")
            return

        linhas = [
            f"=== FECHAMENTO DO DIA {data_busca} ===\n",
            f"{'MOTOBOY':<18} {'TIPO':<8} {'ENTREGAS':<10} {'DIÁRIA':<12} {'TOTAL':<12} {'KM':<8}",
            "-" * 72
        ]

        total_geral = 0.0
        for reg in registros:
            _, nome, _, taxa, entregas, km_total, diaria, total, tipo = reg
            total_geral += total
            diaria_str = f"R$ {diaria:,.2f}".replace(".", ",") if tipo == "extra" else "-"
            total_str = f"R$ {total:,.2f}".replace(".", ",")
            km_str = f"{km_total:g}" if tipo == "fixo" else "-"

            linhas.append(
                f"{nome.upper():<18} {tipo.upper():<8} {entregas:<10} {diaria_str:<12} {total_str:<12} {km_str:<8}"
            )

        linhas.append("-" * 72)
        linhas.append(f"TOTAL GERAL DO DIA: R$ {total_geral:,.2f}".replace(".", ","))
        self.escrever_resultado_historico("\n".join(linhas))

    def acao_imprimir_dia_historico(self, tipo):
        data_busca = self.ent_busca_dia.get().strip()
        if not data_busca:
            messagebox.showwarning("Aviso", "Informe a data no campo de Consulta Diária.")
            return

        enviado = imprimir_folha(data_busca, tipo)
        if enviado:
            messagebox.showinfo(
                "Impressão Enviada",
                f"Folha de {tipo.upper()}S do dia {data_busca} enviada para impressão!"
            )
        else:
            messagebox.showwarning(
                "Sem Dados",
                f"Nenhum registro de '{tipo}' encontrado no banco para o dia {data_busca}."
            )

    def acao_ver_semanal(self):
        inicio = self.ent_sem_inicio.get().strip()
        fim = self.ent_sem_fim.get().strip()

        try:
            fixos = consultar_semanal_fixos(inicio, fim)
        except ValueError:
            messagebox.showerror("Data Inválida", "Digite as datas no formato DD-MM-AAAA (ex: 10-12-2026).")
            return

        if not fixos:
            self.escrever_resultado_historico(f"Nenhum lançamento de motoboy fixo entre {inicio} e {fim}.")
            return

        resumo = agrupar_resumo_semanal(fixos, inicio, fim)

        linhas = [
            f"=== RESUMO SEMANAL DOS FIXOS ({inicio} a {fim}) ===\n",
            f"{'MOTOBOY':<20} {'ENTREGAS':<12} {'KM TOTAL':<12} {'TOTAL A RECEBER':<16}",
            "-" * 64
        ]

        total_semana = 0.0
        for r in resumo:
            _, nome, _, _, entregas, km_total, _, total, _ = r
            total_semana += total
            total_str = f"R$ {total:,.2f}".replace(".", ",")
            linhas.append(f"{nome.upper():<20} {entregas:<12} {km_total:<12g} {total_str:<16}")

        linhas.append("-" * 64)
        linhas.append(f"TOTAL GERAL DA SEMANA: R$ {total_semana:,.2f}".replace(".", ","))
        linhas.append("\n\n=== DETALHAMENTO DIA A DIA ===\n")
        linhas.append(f"{'DATA':<14} {'MOTOBOY':<18} {'ENTREGAS':<10} {'KM':<10} {'TOTAL':<14}")
        linhas.append("-" * 68)

        for reg in fixos:
            _, nome, data, _, entregas, km_total, _, total, _ = reg
            total_str = f"R$ {total:,.2f}".replace(".", ",")
            linhas.append(f"{data:<14} {nome.upper():<18} {entregas:<10} {km_total:<10g} {total_str:<14}")

        self.escrever_resultado_historico("\n".join(linhas))

    def acao_exportar_semanal(self):
        inicio = self.ent_sem_inicio.get().strip()
        fim = self.ent_sem_fim.get().strip()

        try:
            arquivo = gerar_relatorio_semanal_fixos(inicio, fim)
        except ValueError:
            messagebox.showerror("Data Inválida", "Digite as datas no formato DD-MM-AAAA.")
            return

        if arquivo:
            messagebox.showinfo("Excel Semanal Gerado", f"Planilha salva com sucesso:\n{arquivo}")
        else:
            messagebox.showwarning("Sem Dados", f"Nenhum registro de fixos encontrado entre {inicio} e {fim}.")

    def acao_atualizar_fixos(self):
        data = self.entry_data.get().strip()
        if not data:
            messagebox.showwarning("Aviso", "Informe a data do lançamento que deseja atualizar.")
            return
        try:
            salvos = self._gravar_fixos_no_banco(data)
            if salvos > 0:
                messagebox.showinfo("Atualizado", f"Registros de FIXOS do dia {data} atualizados no banco!")
            else:
                messagebox.showwarning("Aviso", "Preencha as entregas de pelo menos um motoboy fixo.")
        except ValueError:
            messagebox.showerror("Erro de Digitação", "Verifique se Taxa, Entregas e KM contêm apenas números válidos.")

    def acao_atualizar_extras(self):
        data = self.entry_data.get().strip()
        if not data:
            messagebox.showwarning("Aviso", "Informe a data do lançamento que deseja atualizar.")
            return
        try:
            salvos = self._gravar_extras_no_banco(data)
            if salvos > 0:
                messagebox.showinfo("Atualizado", f"Registros de EXTRAS do dia {data} atualizados no banco!")
            else:
                messagebox.showwarning("Aviso", "Preencha nome e entregas de pelo menos um motoboy extra.")
        except ValueError:
            messagebox.showerror("Erro de Digitação",
                                 "Verifique se Taxa, Entregas e Diária contêm apenas números válidos.")