import tkinter as tk
from tkinter import ttk, messagebox

CATEGORIES = [
    "brinquedos",
    "utensílios domésticos",
    "informática",
    "material escolar",
]

class MainView:
    def __init__(self, controller):
        self.controller = controller
        self.root = tk.Tk()
        self.root.title("FCR - Controle de Estoque")
        self.root.geometry("1100x600")
        self.root.minsize(1000, 560)

        self.selected_id = None

        self._build_form()
        self._build_actions()
        self._build_filters()
        self._build_table()
        self._layout_grid()

    def run(self):
        self.root.mainloop()

    # ----- UI builders -----
    def _build_form(self):
        self.frm_form = ttk.LabelFrame(self.root, text="Cadastro / Edição")
        self.var_desc = tk.StringVar()
        self.var_ncm = tk.StringVar()
        self.var_categoria = tk.StringVar(value=CATEGORIES[2])
        self.var_qtd = tk.StringVar(value="0")
        self.var_pc_unit = tk.StringVar(value="0,00")
        self.var_pv_unit = tk.StringVar(value="0,00")

        ttk.Label(self.frm_form, text="Descrição:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.ent_desc = ttk.Entry(self.frm_form, textvariable=self.var_desc, width=50)
        self.ent_desc.grid(row=0, column=1, columnspan=3, sticky="ew", padx=4, pady=4)

        ttk.Label(self.frm_form, text="NCM (8 dígitos):").grid(row=1, column=0, sticky="w", padx=4, pady=4)
        self.ent_ncm = ttk.Entry(self.frm_form, textvariable=self.var_ncm, width=20)
        self.ent_ncm.grid(row=1, column=1, sticky="w", padx=4, pady=4)

        ttk.Label(self.frm_form, text="Categoria:").grid(row=1, column=2, sticky="e", padx=4, pady=4)
        self.cmb_categoria = ttk.Combobox(self.frm_form, values=CATEGORIES, textvariable=self.var_categoria, state="readonly", width=28)
        self.cmb_categoria.grid(row=1, column=3, sticky="w", padx=4, pady=4)

        ttk.Label(self.frm_form, text="Quantidade:").grid(row=2, column=0, sticky="w", padx=4, pady=4)
        self.ent_qtd = ttk.Entry(self.frm_form, textvariable=self.var_qtd, width=12)
        self.ent_qtd.grid(row=2, column=1, sticky="w", padx=4, pady=4)

        ttk.Label(self.frm_form, text="Preço compra unit.:").grid(row=2, column=2, sticky="e", padx=4, pady=4)
        self.ent_pc_unit = ttk.Entry(self.frm_form, textvariable=self.var_pc_unit, width=18)
        self.ent_pc_unit.grid(row=2, column=3, sticky="w", padx=4, pady=4)

        ttk.Label(self.frm_form, text="Preço venda unit.:").grid(row=3, column=2, sticky="e", padx=4, pady=4)
        self.ent_pv_unit = ttk.Entry(self.frm_form, textvariable=self.var_pv_unit, width=18)
        self.ent_pv_unit.grid(row=3, column=3, sticky="w", padx=4, pady=4)

    def _build_actions(self):
        self.frm_actions = ttk.Frame(self.root)

        self.btn_add = ttk.Button(self.frm_actions, text="Cadastrar", command=self._on_add)
        self.btn_update = ttk.Button(self.frm_actions, text="Atualizar", command=self._on_update)
        self.btn_delete = ttk.Button(self.frm_actions, text="Remover", command=self._on_delete)
        self.btn_clear = ttk.Button(self.frm_actions, text="Limpar", command=self.clear_form)

        self.btn_pdf_all = ttk.Button(self.frm_actions, text="Relatório (todos)", command=lambda: self.controller.export_pdf(None))
        self.btn_pdf_cat = ttk.Button(self.frm_actions, text="Relatório (categoria)", command=self._on_pdf_category)

    def _build_filters(self):
        self.frm_filters = ttk.LabelFrame(self.root, text="Buscar / Filtrar")
        self.var_f_desc = tk.StringVar()
        self.var_f_ncm = tk.StringVar()
        self.var_f_categoria = tk.StringVar(value="")

        ttk.Label(self.frm_filters, text="Descrição:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.ent_f_desc = ttk.Entry(self.frm_filters, textvariable=self.var_f_desc, width=40)
        self.ent_f_desc.grid(row=0, column=1, sticky="w", padx=4, pady=4)

        ttk.Label(self.frm_filters, text="NCM:").grid(row=0, column=2, sticky="e", padx=4, pady=4)
        self.ent_f_ncm = ttk.Entry(self.frm_filters, textvariable=self.var_f_ncm, width=14)
        self.ent_f_ncm.grid(row=0, column=3, sticky="w", padx=4, pady=4)

        ttk.Label(self.frm_filters, text="Categoria:").grid(row=0, column=4, sticky="e", padx=4, pady=4)
        vals = [""] + CATEGORIES
        self.cmb_f_categoria = ttk.Combobox(self.frm_filters, values=vals, textvariable=self.var_f_categoria, state="readonly", width=28)
        self.cmb_f_categoria.grid(row=0, column=5, sticky="w", padx=4, pady=4)

        self.btn_filter = ttk.Button(self.frm_filters, text="Buscar/Filtrar", command=self._on_filter)
        self.btn_reset = ttk.Button(self.frm_filters, text="Limpar filtros", command=self._on_reset_filters)

        self.btn_filter.grid(row=0, column=6, sticky="w", padx=6)
        self.btn_reset.grid(row=0, column=7, sticky="w", padx=6)

    def _build_table(self):
        self.frm_table = ttk.Frame(self.root)
        self.tree = ttk.Treeview(
            self.frm_table,
            columns=("id","descricao","ncm","categoria","quantidade","pcu","pct","pvu","pvt"),
            show="headings",
            height=14
        )
        cols = {
            "id": ("ID", 70),
            "descricao": ("Descrição", 260),
            "ncm": ("NCM", 100),
            "categoria": ("Categoria", 150),
            "quantidade": ("Qtd", 70),
            "pcu": ("Compra Un.", 120),
            "pct": ("Compra Tot.", 120),
            "pvu": ("Venda Un.", 120),
            "pvt": ("Venda Tot.", 120),
        }
        for k, (text, width) in cols.items():
            self.tree.heading(k, text=text)
            self.tree.column(k, width=width, anchor="center")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        vsb = ttk.Scrollbar(self.frm_table, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self.frm_table, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.frm_table.grid_rowconfigure(0, weight=1)
        self.frm_table.grid_columnconfigure(0, weight=1)

    def _layout_grid(self):
        self.frm_form.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=8)
        self.frm_actions.grid(row=1, column=0, sticky="w", padx=8, pady=4)
        self.frm_filters.grid(row=2, column=0, sticky="e", padx=8, pady=4)
        self.frm_table.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=8, pady=8)

        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        # actions buttons inline
        for i, btn in enumerate([self.btn_add, self.btn_update, self.btn_delete, self.btn_clear, self.btn_pdf_all, self.btn_pdf_cat]):
            btn.grid(row=0, column=i, padx=6, pady=6)

    # ----- Helpers -----
    def get_form_data(self):
        return {
            "descricao": self.var_desc.get(),
            "ncm": self.var_ncm.get(),
            "categoria": self.var_categoria.get(),
            "quantidade": self.var_qtd.get(),
            "preco_compra_unit": self.var_pc_unit.get(),
            "preco_venda_unit": self.var_pv_unit.get(),
        }

    def clear_form(self):
        self.selected_id = None
        self.var_desc.set("")
        self.var_ncm.set("")
        self.var_categoria.set(CATEGORIES[2])
        self.var_qtd.set("0")
        self.var_pc_unit.set("0,00")
        self.var_pv_unit.set("0,00")
        self.tree.selection_remove(self.tree.selection())

    def load_table(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in rows:
            self.tree.insert("", "end", values=(
                r["id"], r["descricao"], r["ncm"], r["categoria"], r["quantidade"],
                r["preco_compra_unit"], r["preco_compra_total"],
                r["preco_venda_unit"], r["preco_venda_total"]
            ))

    def show_error(self, msg):
        messagebox.showerror("Erro", msg)

    def show_info(self, msg):
        messagebox.showinfo("Informação", msg)

    # ----- Events -----
    def _on_add(self):
        self.controller.add_product(self.get_form_data())

    def _on_update(self):
        self.controller.update_product(self.selected_id, self.get_form_data())

    def _on_delete(self):
        if self.selected_id is None:
            self.show_error("Selecione um item para remover.")
            return
        if messagebox.askyesno("Confirmar", "Deseja remover o item selecionado?"):
            self.controller.delete_product(self.selected_id)

    def _on_filter(self):
        self.controller.apply_filters(
            desc=self.var_f_desc.get().strip(),
            categoria=self.var_f_categoria.get().strip() or None,
            ncm=self.var_f_ncm.get().strip()
        )

    def _on_reset_filters(self):
        self.var_f_desc.set("")
        self.var_f_ncm.set("")
        self.var_f_categoria.set("")
        self.controller.apply_filters()

    def _on_pdf_category(self):
        cat = self.var_f_categoria.get().strip()
        if not cat:
            # se não selecionou nos filtros, usa a do formulário
            cat = self.var_categoria.get().strip()
        self.controller.export_pdf(cat)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        # values order: id, desc, ncm, cat, qtd, pcu, pct, pvu, pvt
        try:
            self.selected_id = int(values[0])
        except Exception:
            self.selected_id = None

        self.var_desc.set(values[1])
        self.var_ncm.set(values[2])
        self.var_categoria.set(values[3])
        self.var_qtd.set(str(values[4]))
        # Os preços na tabela estão formatados (R$ 1.234,56); removemos prefixo e normalizamos
        def _clean_price(s):
            s = str(s).replace("R$", "").strip()
            s = s.replace(".", "").replace(",", ".")
            return s
        self.var_pc_unit.set(_clean_price(values[5]).replace(".", ","))  # volta a vírgula
        self.var_pv_unit.set(_clean_price(values[7]).replace(".", ","))  # volta a vírgula
