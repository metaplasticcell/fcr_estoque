from datetime import datetime

VALID_CATEGORIES = [
    "brinquedos",
    "utensílios domésticos",
    "informática",
    "material escolar",
]

def _to_float_br(value: str) -> float:
    if value is None:
        return 0.0
    # aceita "1.234,56" ou "1234.56" ou "1234,56"
    value = str(value).strip()
    if value == "":
        return 0.0
    value = value.replace(".", "").replace(",", ".")
    return float(value)

def _format_currency_br(value: float) -> str:
    s = f"{value:,.2f}"
    # "1,234.56" -> "1.234,56"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"

class ProductController:
    def __init__(self, model, report_generator):
        self.model = model
        self.report = report_generator
        self.view = None

    def set_view(self, view):
        self.view = view
        self.refresh_table()

    def validate_form(self, data, editing=False):
        errors = []

        desc = (data.get("descricao") or "").strip()
        ncm = (data.get("ncm") or "").strip()
        categoria = (data.get("categoria") or "").strip()
        quantidade_raw = data.get("quantidade")
        pc_raw = data.get("preco_compra_unit")
        pv_raw = data.get("preco_venda_unit")

        if not desc:
            errors.append("Descrição é obrigatória.")
        if not ncm.isdigit() or len(ncm) != 8:
            errors.append("NCM deve conter exatamente 8 dígitos numéricos.")
        if categoria not in VALID_CATEGORIES:
            errors.append("Categoria inválida.")
        try:
            quantidade = int(str(quantidade_raw).strip())
            if quantidade < 0:
                errors.append("Quantidade não pode ser negativa.")
        except Exception:
            errors.append("Quantidade deve ser um inteiro.")
            quantidade = None

        try:
            preco_compra_unit = _to_float_br(pc_raw)
            if preco_compra_unit < 0:
                errors.append("Preço de compra unitário não pode ser negativo.")
        except Exception:
            errors.append("Preço de compra unitário inválido.")
            preco_compra_unit = None

        try:
            preco_venda_unit = _to_float_br(pv_raw)
            if preco_venda_unit < 0:
                errors.append("Preço de venda unitário não pode ser negativo.")
        except Exception:
            errors.append("Preço de venda unitário inválido.")
            preco_venda_unit = None

        if errors:
            return False, errors

        preco_compra_total = (quantidade or 0) * (preco_compra_unit or 0.0)
        preco_venda_total = (quantidade or 0) * (preco_venda_unit or 0.0)

        payload = {
            "descricao": desc,
            "ncm": ncm,
            "categoria": categoria,
            "quantidade": quantidade,
            "preco_compra_unit": preco_compra_unit,
            "preco_venda_unit": preco_venda_unit,
            "preco_compra_total": preco_compra_total,
            "preco_venda_total": preco_venda_total,
            "updated_at": datetime.now().isoformat(timespec="seconds"),
        }
        if not editing:
            payload["created_at"] = payload["updated_at"]

        return True, payload

    def add_product(self, data):
        ok, result = self.validate_form(data, editing=False)
        if not ok:
            self.view.show_error("\n".join(result))
            return
        self.model.create_product(result)
        self.view.clear_form()
        self.refresh_table()
        self.view.show_info("Produto cadastrado com sucesso.")

    def update_product(self, product_id, data):
        if product_id is None:
            self.view.show_error("Selecione um item para atualizar.")
            return
        ok, result = self.validate_form(data, editing=True)
        if not ok:
            self.view.show_error("\n".join(result))
            return
        self.model.update_product(product_id, result)
        self.view.clear_form()
        self.refresh_table()
        self.view.show_info("Produto atualizado com sucesso.")

    def delete_product(self, product_id):
        if product_id is None:
            self.view.show_error("Selecione um item para remover.")
            return
        self.model.delete_product(product_id)
        self.view.clear_form()
        self.refresh_table()
        self.view.show_info("Produto removido com sucesso.")

    def refresh_table(self, filters=None):
        filters = filters or {}
        products = self.model.get_products(filters)
        # formata linhas para a tabela
        formatted = []
        for p in products:
            formatted.append({
                "id": p["id"],
                "descricao": p["descricao"],
                "ncm": p["ncm"],
                "categoria": p["categoria"],
                "quantidade": p["quantidade"],
                "preco_compra_unit": _format_currency_br(p["preco_compra_unit"]),
                "preco_compra_total": _format_currency_br(p["preco_compra_total"]),
                "preco_venda_unit": _format_currency_br(p["preco_venda_unit"]),
                "preco_venda_total": _format_currency_br(p["preco_venda_total"]),
            })
        self.view.load_table(formatted)

    def apply_filters(self, desc=None, categoria=None, ncm=None):
        filters = {}
        if desc:
            filters["descricao"] = desc
        if categoria and categoria in VALID_CATEGORIES:
            filters["categoria"] = categoria
        if ncm:
            filters["ncm"] = ncm
        self.refresh_table(filters=filters)

    def export_pdf(self, categoria=None):
        filters = {}
        title_suffix = " - Todos os produtos"
        if categoria and categoria in VALID_CATEGORIES:
            filters["categoria"] = categoria
            title_suffix = f" - Categoria: {categoria}"
        items = self.model.get_products(filters)
        if not items:
            self.view.show_error("Nenhum item encontrado para o relatório.")
            return

        # somas
        soma_pc_unit = sum(p["preco_compra_unit"] for p in items)
        soma_pc_total = sum(p["preco_compra_total"] for p in items)
        soma_pv_unit = sum(p["preco_venda_unit"] for p in items)
        soma_pv_total = sum(p["preco_venda_total"] for p in items)

        company = {
            "name": "FCR",
            "address": "Rua Voluntários da Pátria, 946 - Centro - Rosário do Sul - RS",
            "phone": "55 3231 1758",
        }

        filename = self.report.generate(
            items=items,
            sums={
                "pc_unit": soma_pc_unit,
                "pc_total": soma_pc_total,
                "pv_unit": soma_pv_unit,
                "pv_total": soma_pv_total,
            },
            company=company,
            title=f"Relatório de Estoque{title_suffix}",
            category=filters.get("categoria"),
        )

        self.view.show_info(f"Relatório gerado: {filename}")
