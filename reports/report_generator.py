from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import os
from reportlab.platypus import Table, Image, TableStyle, Paragraph, SimpleDocTemplate, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
styles = getSampleStyleSheet()


# cria um estilo centralizado baseado no "Normal"
centered = styles["Normal"].clone('centered')
centered.alignment = TA_CENTER

# cria um estilo centralizado baseado no "Title"
centered_title = styles["Title"].clone('centered_title')
centered_title.alignment = TA_CENTER

def _format_currency_br(value: float) -> str:
    s = f"{value:,.2f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"

class ReportGenerator:
    def __init__(self):
        base = Path(__file__).resolve().parents[1]
        self.output_dir = base / "relatorios"
        self.output_dir.mkdir(exist_ok=True)
        self.assets_dir = Path(__file__).parent.parent / "assets"

    def generate(self, items, sums, company, title="Relatório de Estoque", category=None) -> str:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        cat_slug = category.replace(" ", "_") if category else "todos"
        filename = self.output_dir / f"relatorio_estoque_{cat_slug}_{ts}.pdf"

        doc = SimpleDocTemplate(
            str(filename),
            pagesize=landscape(A4),
            leftMargin=24,
            rightMargin=24,
            topMargin=24,
            bottomMargin=24,
    )
        styles = getSampleStyleSheet()
        story = []

        # --- Inserir logo no topo ---
        logo_path = self.assets_dir / "logo_fcr.png"
        if logo_path.exists():
            img = Image(str(logo_path), width=80, height=80)
            story.append(img)
            story.append(Spacer(1, 12))
        else:
            print(f"⚠ Logo não encontrado em: {logo_path}")

        # --- Cabeçalho ---
        header_text = f"{company['name']} — {company['address']} — Fone: {company['phone']}"
        story.append(Paragraph(header_text, centered))
        story.append(Paragraph(f"<b>{title}</b>", centered_title))
        story.append(Paragraph(f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", centered))
        story.append(Spacer(1, 12))


        # Tabela
        data = [
            [
                "ID",
                "Descrição",
                "NCM",
                "Categoria",
                "Qtd",
                "Compra Un.",
                "Compra Tot.",
                "Venda Un.",
                "Venda Tot.",
            ]
        ]

        for p in items:
            data.append([
                p["id"],
                p["descricao"],
                p["ncm"],
                p["categoria"],
                p["quantidade"],
                _format_currency_br(p["preco_compra_unit"]),
                _format_currency_br(p["preco_compra_total"]),
                _format_currency_br(p["preco_venda_unit"]),
                _format_currency_br(p["preco_venda_total"]),
            ])

        # Rodapé com somas
        data.append([
            "",
            "SOMAS",
            "",
            "",
            "",
            _format_currency_br(sums["pc_unit"]),
            _format_currency_br(sums["pc_total"]),
            _format_currency_br(sums["pv_unit"]),
            _format_currency_br(sums["pv_total"]),
        ])

        table = Table(data, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
            ("TEXTCOLOR", (0,0), (-1,0), colors.black),
            ("ALIGN", (0,0), (-1,-1), "CENTER"),
            ("ALIGN", (1,1), (1,-2), "LEFT"),
            ("ALIGN", (4,1), (4,-2), "RIGHT"),
            ("ALIGN", (5,1), (-1,-2), "RIGHT"),
            ("FONT", (0,0), (-1,0), "Helvetica-Bold"),
            ("GRID", (0,0), (-1,-1), 0.25, colors.grey),
            ("BACKGROUND", (0,-1), (-1,-1), colors.whitesmoke),
            ("FONT", (1,-1), (1,-1), "Helvetica-Bold"),
        ]))

        story.append(table)
        doc.build(story)
        os.startfile(str(filename))
        return str(filename)
