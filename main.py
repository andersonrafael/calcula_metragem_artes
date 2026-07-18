#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculadora de Metragem Linear de Artes
=========================================
Mede o tamanho de arquivos PDF (artes de sublimacao/estamparia), calcula o
metro linear de cada um (considerando a maior dimensao da pagina como o
comprimento consumido no rolo) e gera um relatorio em PDF com a metragem e
o valor de cada arquivo, alem do total geral.

Uso com interface grafica (recomendado):
    Basta dar duplo-clique no executavel (ou rodar "python main.py" sem
    argumentos). Uma janela permitira escolher os PDFs, o valor do metro
    linear e onde salvar o relatorio.

Uso via linha de comando:
    python main.py arquivo1.pdf arquivo2.pdf --preco 7.00 --saida relatorio.pdf
"""

import argparse
import os
import sys
from datetime import datetime

try:
    from pypdf import PdfReader
except ImportError:
    print("Erro: biblioteca 'pypdf' nao encontrada. Instale com: pip install pypdf")
    sys.exit(1)

# 1 ponto PDF = 1/72 polegada
PTS_TO_M = 25.4 / 72 / 1000

PRECO_PADRAO = 7.00


def formatar_moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_num(valor, casas=3):
    return f"{valor:.{casas}f}".replace(".", ",")


def medir_pdf(caminho):
    """Retorna (largura_m, altura_m, linear_m) da 1a pagina de um PDF."""
    reader = PdfReader(caminho)
    if len(reader.pages) == 0:
        raise ValueError("PDF sem paginas")
    page = reader.pages[0]
    largura_pt = float(page.mediabox.width)
    altura_pt = float(page.mediabox.height)
    largura_m = largura_pt * PTS_TO_M
    altura_m = altura_pt * PTS_TO_M
    # A maior dimensao e tratada como o comprimento (metro linear) consumido
    # no rolo; a menor e a largura do rolo/arte.
    linear_m = max(largura_m, altura_m)
    return largura_m, altura_m, linear_m


def calcular(arquivos, preco_por_metro):
    """Calcula a metragem e o valor de uma lista de arquivos PDF."""
    resultados = []
    total_m = 0.0
    total_valor = 0.0
    for caminho in arquivos:
        nome = os.path.basename(caminho)
        try:
            largura_m, altura_m, linear_m = medir_pdf(caminho)
        except Exception as e:
            resultados.append({"arquivo": nome, "erro": str(e)})
            continue
        valor = linear_m * preco_por_metro
        total_m += linear_m
        total_valor += valor
        resultados.append({
            "arquivo": nome,
            "largura_m": largura_m,
            "altura_m": altura_m,
            "linear_m": linear_m,
            "valor": valor,
        })
    return resultados, total_m, total_valor


def gerar_relatorio_pdf(resultados, total_m, total_valor, preco_por_metro, caminho_saida):
    """Gera um PDF com a metragem e o valor parcial/total de cada arquivo."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

    styles = getSampleStyleSheet()
    titulo_style = ParagraphStyle("Titulo", parent=styles["Title"], fontSize=16)
    sub_style = ParagraphStyle("Sub", parent=styles["Normal"], fontSize=10, textColor=colors.grey)

    doc = SimpleDocTemplate(
        caminho_saida, pagesize=A4,
        topMargin=20 * mm, bottomMargin=20 * mm,
        leftMargin=15 * mm, rightMargin=15 * mm,
    )
    elementos = []
    elementos.append(Paragraph("Relatorio de Metragem Linear de Artes", titulo_style))
    elementos.append(Paragraph(f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')}", sub_style))
    elementos.append(Paragraph(f"Valor por metro linear: {formatar_moeda(preco_por_metro)}", sub_style))
    elementos.append(Spacer(1, 8 * mm))

    dados = [["Arquivo", "Largura (m)", "Altura (m)", "Metro Linear", "Valor (R$)"]]
    for r in resultados:
        if "erro" in r:
            dados.append([r["arquivo"], "-", "-", "-", f"ERRO: {r['erro']}"])
        else:
            dados.append([
                r["arquivo"],
                formatar_num(r["largura_m"]),
                formatar_num(r["altura_m"]),
                formatar_num(r["linear_m"]),
                formatar_num(r["valor"], 2),
            ])
    dados.append(["TOTAL", "", "", formatar_num(total_m), formatar_num(total_valor, 2)])

    tabela = Table(dados, colWidths=[70 * mm, 27 * mm, 27 * mm, 27 * mm, 27 * mm], repeatRows=1)
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#222222")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -2), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#f5f5f5")]),
        ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    elementos.append(tabela)

    n_arquivos = len([r for r in resultados if "erro" not in r])
    elementos.append(Spacer(1, 6 * mm))
    elementos.append(Paragraph(
        f"Total de arquivos calculados: {n_arquivos} | "
        f"Total em metros lineares: {formatar_num(total_m)} m | "
        f"Valor total: {formatar_moeda(total_valor)}",
        sub_style,
    ))

    doc.build(elementos)


# --------------------------------------------------------------------------
# Modo linha de comando
# --------------------------------------------------------------------------
def rodar_cli(argv):
    parser = argparse.ArgumentParser(description="Calcula metro linear de PDFs e gera relatorio.")
    parser.add_argument("arquivos", nargs="+", help="Arquivos PDF de entrada")
    parser.add_argument("--preco", type=float, default=PRECO_PADRAO, help="Valor do metro linear (R$)")
    parser.add_argument("--saida", default="relatorio_metragem.pdf", help="Caminho do PDF de saida")
    args = parser.parse_args(argv)

    resultados, total_m, total_valor = calcular(args.arquivos, args.preco)
    gerar_relatorio_pdf(resultados, total_m, total_valor, args.preco, args.saida)

    for r in resultados:
        if "erro" in r:
            print(f"[ERRO] {r['arquivo']}: {r['erro']}")
        else:
            print(f"{r['arquivo']}: {formatar_num(r['linear_m'])} m -> {formatar_moeda(r['valor'])}")
    print(f"\nTOTAL: {formatar_num(total_m)} m -> {formatar_moeda(total_valor)}")
    print(f"Relatorio salvo em: {os.path.abspath(args.saida)}")


# --------------------------------------------------------------------------
# Modo interface grafica (Tkinter)
# --------------------------------------------------------------------------
def rodar_gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    class App(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Calculadora de Metragem Linear de Artes")
            self.geometry("820x640")
            self.minsize(700, 520)
            self.resizable(True, True)
            self.arquivos = []
            # Ultimo resultado calculado (usado pelo botao "Gerar PDF")
            self.resultados = None
            self.total_m = 0.0
            self.total_valor = 0.0
            self.preco_usado = PRECO_PADRAO

            frame_top = ttk.Frame(self, padding=10)
            frame_top.pack(fill="x")

            ttk.Button(frame_top, text="Selecionar PDFs...", command=self.selecionar_arquivos).pack(side="left")
            ttk.Button(frame_top, text="Selecionar pasta...", command=self.selecionar_pasta).pack(side="left", padx=6)
            ttk.Button(frame_top, text="Limpar lista", command=self.limpar_lista).pack(side="left")

            frame_preco = ttk.Frame(self, padding=(10, 0))
            frame_preco.pack(fill="x")
            ttk.Label(frame_preco, text="Valor do metro linear (R$):").pack(side="left")
            self.preco_var = tk.StringVar(value=f"{PRECO_PADRAO:.2f}")
            ttk.Entry(frame_preco, textvariable=self.preco_var, width=10).pack(side="left", padx=6)
            ttk.Button(frame_preco, text="Calcular", command=self.calcular_click).pack(side="left", padx=10)

            # Lista de arquivos selecionados (entrada)
            frame_lista = ttk.LabelFrame(self, text="Arquivos selecionados", padding=8)
            frame_lista.pack(fill="x", padx=10, pady=(6, 6))
            self.listbox = tk.Listbox(frame_lista, height=5)
            self.listbox.pack(side="left", fill="both", expand=True)
            scrollbar = ttk.Scrollbar(frame_lista, command=self.listbox.yview)
            scrollbar.pack(side="right", fill="y")
            self.listbox.config(yscrollcommand=scrollbar.set)

            # Tabela de resultados (mostrada na tela apos calcular)
            frame_resultado = ttk.LabelFrame(self, text="Resultado", padding=8)
            frame_resultado.pack(fill="both", expand=True, padx=10, pady=(0, 6))

            colunas = ("arquivo", "largura", "altura", "linear", "valor")
            self.tree = ttk.Treeview(frame_resultado, columns=colunas, show="headings")
            self.tree.heading("arquivo", text="Arquivo")
            self.tree.heading("largura", text="Largura (m)")
            self.tree.heading("altura", text="Altura (m)")
            self.tree.heading("linear", text="Metro Linear")
            self.tree.heading("valor", text="Valor (R$)")
            self.tree.column("arquivo", width=280, anchor="w")
            self.tree.column("largura", width=100, anchor="e")
            self.tree.column("altura", width=100, anchor="e")
            self.tree.column("linear", width=110, anchor="e")
            self.tree.column("valor", width=110, anchor="e")
            self.tree.pack(side="left", fill="both", expand=True)
            tree_scroll = ttk.Scrollbar(frame_resultado, command=self.tree.yview)
            tree_scroll.pack(side="right", fill="y")
            self.tree.config(yscrollcommand=tree_scroll.set)

            # Total em destaque
            self.total_var = tk.StringVar(value="Total: -")
            ttk.Label(
                self, textvariable=self.total_var, padding=(10, 4),
                font=("TkDefaultFont", 12, "bold"),
            ).pack(fill="x")

            frame_bottom = ttk.Frame(self, padding=10)
            frame_bottom.pack(fill="x")
            ttk.Button(frame_bottom, text="Gerar relatorio em PDF", command=self.gerar_pdf_click).pack(side="right")

            self.status_var = tk.StringVar(value="Nenhum arquivo selecionado.")
            ttk.Label(self, textvariable=self.status_var, padding=10).pack(fill="x")

        def selecionar_arquivos(self):
            caminhos = filedialog.askopenfilenames(
                title="Selecione os PDFs das artes",
                filetypes=[("Arquivos PDF", "*.pdf")],
            )
            for c in caminhos:
                if c not in self.arquivos:
                    self.arquivos.append(c)
                    self.listbox.insert("end", os.path.basename(c))
            self.status_var.set(f"{len(self.arquivos)} arquivo(s) selecionado(s). Clique em Calcular.")

        def selecionar_pasta(self):
            pasta = filedialog.askdirectory(title="Selecione a pasta com os PDFs")
            if not pasta:
                return
            for nome in sorted(os.listdir(pasta)):
                if nome.lower().endswith(".pdf"):
                    caminho = os.path.join(pasta, nome)
                    if caminho not in self.arquivos:
                        self.arquivos.append(caminho)
                        self.listbox.insert("end", nome)
            self.status_var.set(f"{len(self.arquivos)} arquivo(s) selecionado(s). Clique em Calcular.")

        def limpar_lista(self):
            self.arquivos = []
            self.listbox.delete(0, "end")
            self.tree.delete(*self.tree.get_children())
            self.resultados = None
            self.total_m = 0.0
            self.total_valor = 0.0
            self.total_var.set("Total: -")
            self.status_var.set("Nenhum arquivo selecionado.")

        def calcular_click(self):
            if not self.arquivos:
                messagebox.showwarning("Aviso", "Selecione ao menos um arquivo PDF.")
                return
            try:
                preco = float(self.preco_var.get().replace(",", "."))
            except ValueError:
                messagebox.showerror("Erro", "Valor do metro linear invalido.")
                return

            resultados, total_m, total_valor = calcular(self.arquivos, preco)
            self.resultados = resultados
            self.total_m = total_m
            self.total_valor = total_valor
            self.preco_usado = preco

            # Mostra o resultado na tabela da tela
            self.tree.delete(*self.tree.get_children())
            erros = 0
            for r in resultados:
                if "erro" in r:
                    erros += 1
                    self.tree.insert("", "end", values=(r["arquivo"], "-", "-", "-", f"ERRO: {r['erro']}"))
                else:
                    self.tree.insert("", "end", values=(
                        r["arquivo"],
                        formatar_num(r["largura_m"]),
                        formatar_num(r["altura_m"]),
                        formatar_num(r["linear_m"]),
                        formatar_num(r["valor"], 2),
                    ))

            self.total_var.set(
                f"Total: {formatar_num(total_m)} m   |   Valor total: {formatar_moeda(total_valor)}"
            )
            status = f"Calculo concluido: {len(resultados) - erros} arquivo(s) ok"
            if erros:
                status += f", {erros} com erro"
            status += ". Agora voce pode gerar o PDF."
            self.status_var.set(status)

        def gerar_pdf_click(self):
            if self.resultados is None:
                messagebox.showwarning("Aviso", "Clique em Calcular antes de gerar o relatorio.")
                return

            saida = filedialog.asksaveasfilename(
                title="Salvar relatorio como",
                defaultextension=".pdf",
                initialfile="relatorio_metragem.pdf",
                filetypes=[("Arquivo PDF", "*.pdf")],
            )
            if not saida:
                return

            gerar_relatorio_pdf(self.resultados, self.total_m, self.total_valor, self.preco_usado, saida)
            messagebox.showinfo("Concluido", f"Relatorio salvo em:\n{saida}")
            self.status_var.set(f"Relatorio gerado: {saida}")

    App().mainloop()


def main():
    argv = sys.argv[1:]
    if argv:
        rodar_cli(argv)
        return
    try:
        rodar_gui()
    except ImportError:
        print("Tkinter nao disponivel neste ambiente. Use o modo linha de comando:")
        print("  python main.py arquivo1.pdf arquivo2.pdf --preco 7.00 --saida relatorio.pdf")
        sys.exit(1)


if __name__ == "__main__":
    main()
