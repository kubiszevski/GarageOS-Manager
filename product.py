from tkinter import *
from tkinter import ttk, messagebox
import sqlite3

from config import get_db, normalize

class ProductClass:
    def __init__(self, root):
        self.root = root
        
        self.root.geometry("1450x650+0+50") 
        self.root.title("GarageOS Manager - Gestão de Estoque e Serviços")
        
        self.bg_color = "#F5F6FA"
        self.primary_color = "#D32F2F"
        self.secondary_color = "#2C3E50"
        
        self.root.config(bg=self.bg_color)
        self.root.resizable(False, False)
        self.root.focus_force()
        
        self.var_category, self.cat_list, self.sup_list = StringVar(), [], []
        self.fetch_cat_sup()
        
        self.var_product_id = StringVar()
        self.var_type = StringVar()
        self.var_supplier = StringVar()
        self.var_name = StringVar()
        self.var_price = StringVar()
        self.var_qty = StringVar()
        self.var_min_stock = StringVar(value="5")
        self.var_unit = StringVar()
        self.var_status = StringVar()
        self.search_var = StringVar()

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background=self.secondary_color, foreground="white")
        style.map("Treeview", background=[('selected', self.primary_color)])

        product_frame = Frame(self.root, bd=2, relief=SOLID, bg="white")
        product_frame.place(x=10, y=15, width=500, height=620) 
        
        title = Label(product_frame, text=" Detalhes do Item", font=("Segoe UI", 14, "bold"), bg=self.secondary_color, fg="white", anchor="w")
        title.place(x=0, y=0, relwidth=1, height=35)

        Label(product_frame, text="Tipo do Item:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=50)
        cmb_type = ttk.Combobox(product_frame, textvariable=self.var_type, values=("Peça", "Serviço"), state='readonly', font=("Segoe UI", 11))
        cmb_type.place(x=140, y=50, width=335)
        cmb_type.current(0)

        Label(product_frame, text="Categoria:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=95)
        self.cmb_cat = ttk.Combobox(product_frame, textvariable=self.var_category, values=self.cat_list, state='readonly', font=("Segoe UI", 11))
        self.cmb_cat.place(x=140, y=95, width=290)
        if self.cat_list: self.cmb_cat.current(0)
        
        btn_manage_cat = Button(product_frame, text="✎", command=self.open_category_screen, font=("Segoe UI", 13), bg="#ECF0F1", fg=self.secondary_color, activebackground="#BDC3C7", cursor="hand2", bd=1, relief=SOLID)
        btn_manage_cat.place(x=440, y=95, width=35, height=26)

        Label(product_frame, text="Fornecedor:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=140)
        self.cmb_sup = ttk.Combobox(product_frame, textvariable=self.var_supplier, values=self.sup_list, state='readonly', font=("Segoe UI", 11))
        self.cmb_sup.place(x=140, y=140, width=290)
        if self.sup_list: self.cmb_sup.current(0)
        
        btn_manage_sup = Button(product_frame, text="✎", command=self.open_supplier_screen, font=("Segoe UI", 13), bg="#ECF0F1", fg=self.secondary_color, activebackground="#BDC3C7", cursor="hand2", bd=1, relief=SOLID)
        btn_manage_sup.place(x=440, y=140, width=35, height=26)

        Label(product_frame, text="Descrição:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=185)
        Entry(product_frame, textvariable=self.var_name, font=("Segoe UI", 12), bg="lightyellow", bd=1, relief=SOLID).place(x=140, y=185, width=335)

        Label(product_frame, text="Preço (R$):", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=230)
        Entry(product_frame, textvariable=self.var_price, font=("Segoe UI", 12), bg="lightyellow", bd=1, relief=SOLID).place(x=140, y=230, width=335)

        Label(product_frame, text="Quantidade:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=275)
        Entry(product_frame, textvariable=self.var_qty, font=("Segoe UI", 12), bg="lightyellow", bd=1, relief=SOLID).place(x=140, y=275, width=335)

        Label(product_frame, text="Estoque Mín.:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=320)
        Entry(product_frame, textvariable=self.var_min_stock, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID).place(x=140, y=320, width=335)

        Label(product_frame, text="Unidade:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=365)
        cmb_unit = ttk.Combobox(product_frame, textvariable=self.var_unit, values=("UN", "HORA", "MT", "CX", "KG", "L", "JG", "PAR", "RL", "SV"), state='readonly', font=("Segoe UI", 11))
        cmb_unit.place(x=140, y=365, width=335)
        cmb_unit.current(0)

        Label(product_frame, text="Status:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=410)
        cmb_status = ttk.Combobox(product_frame, textvariable=self.var_status, values=("Ativo", "Inativo"), state='readonly', font=("Segoe UI", 11))
        cmb_status.place(x=140, y=410, width=335)
        cmb_status.current(0)

        Button(product_frame, text="Salvar", command=self.add, font=("Segoe UI", 12, "bold"), bg="#27AE60", fg="white", cursor="hand2", bd=0).place(x=20, y=480, width=105, height=40)
        Button(product_frame, text="Atualizar", command=self.update, font=("Segoe UI", 12, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0).place(x=135, y=480, width=105, height=40)
        Button(product_frame, text="Excluir", command=self.delete, font=("Segoe UI", 12, "bold"), bg="#E74C3C", fg="white", cursor="hand2", bd=0).place(x=250, y=480, width=105, height=40)
        Button(product_frame, text="Limpar", command=self.clear, font=("Segoe UI", 12, "bold"), bg="#95A5A6", fg="white", cursor="hand2", bd=0).place(x=365, y=480, width=110, height=40)

        search_frame = LabelFrame(self.root, text="Busca Inteligente (Descrição, Categoria ou Fornecedor)", font=("Segoe UI", 11, "bold"), bd=2, relief=RIDGE, bg=self.bg_color, fg=self.secondary_color)
        search_frame.place(x=520, y=15, width=910, height=70) 
        
        txt_search = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID)
        txt_search.place(x=15, y=10, width=720, height=28)
        txt_search.bind("<KeyRelease>", self.search)
        
        Button(search_frame, text="Pesquisar", command=self.search, font=("Segoe UI", 11, "bold"), bg=self.secondary_color, fg="white", cursor="hand2", bd=0).place(x=745, y=10, width=150, height=28)

        table_frame = Frame(self.root, bd=2, relief=SOLID, bg="white")
        table_frame.place(x=520, y=100, width=910, height=535)
        
        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        scroll_x = Scrollbar(table_frame, orient=HORIZONTAL)
        
        self.product_table = ttk.Treeview(table_frame, columns=("product_id", "category", "supplier", "name", "price", "quantity", "min_stock", "status", "type", "unit"), yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.product_table.xview)
        scroll_y.config(command=self.product_table.yview)
        
        self.product_table.heading("product_id", text="ID")
        self.product_table.heading("category", text="Categoria")
        self.product_table.heading("supplier", text="Fornecedor")
        self.product_table.heading("name", text="Descrição")
        self.product_table.heading("price", text="Preço")
        self.product_table.heading("quantity", text="Qtde")
        self.product_table.heading("min_stock", text="Estoque Mín.")
        self.product_table.heading("status", text="Status")
        self.product_table.heading("type", text="Tipo")
        self.product_table.heading("unit", text="UN")
        self.product_table["show"] = "headings"
        
        self.product_table.column("product_id", width=40, anchor=CENTER)
        self.product_table.column("category", width=145)
        self.product_table.column("supplier", width=145)
        self.product_table.column("name", width=250)
        self.product_table.column("price", width=70, anchor=CENTER)
        self.product_table.column("quantity", width=50, anchor=CENTER)
        self.product_table.column("min_stock", width=80, anchor=CENTER)
        self.product_table.column("status", width=70, anchor=CENTER)
        self.product_table.column("type", width=60, anchor=CENTER)
        self.product_table.column("unit", width=50, anchor=CENTER)
        
        self.product_table.pack(fill=BOTH, expand=1)
        self.product_table.bind("<ButtonRelease-1>", self.get_data)
        
        self.show()

    def open_category_screen(self):
        from category import CategoryClass
        self.new_win = Toplevel(self.root)
        self.new_obj = CategoryClass(self.new_win, callback_update=self.update_comboboxes)

    def open_supplier_screen(self):
        from supplier import SupplierClass
        self.new_win = Toplevel(self.root)
        self.new_obj = SupplierClass(self.new_win, callback_update=self.update_comboboxes)
        
    def update_comboboxes(self):
        self.fetch_cat_sup()
        self.cmb_cat.config(values=self.cat_list)
        self.cmb_sup.config(values=self.sup_list)

    def fetch_cat_sup(self):
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                
                self.cat_dict = {}
                self.sup_dict = {}

                cur.execute("SELECT category_id, name FROM category ORDER BY name ASC")
                for row in cur.fetchall(): self.cat_dict[row['name']] = row['category_id']
                self.cat_list = ["Selecione"] + list(self.cat_dict.keys())
                
                cur.execute("SELECT supplier_id, name FROM supplier ORDER BY name ASC")
                for row in cur.fetchall(): self.sup_dict[row['name']] = row['supplier_id']
                self.sup_list = ["Selecione"] + list(self.sup_dict.keys())
                
                if hasattr(self, 'cmb_cat'):
                    self.cmb_cat.config(values=self.cat_list)
                    self.cmb_sup.config(values=self.sup_list)
        except sqlite3.Error as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def add(self):
        if self.var_name.get() == "" or self.var_price.get() == "":
            return messagebox.showerror("Erro", "Descrição e Preço são obrigatórios", parent=self.root)
        
        formatted_price = self.var_price.get().replace(',', '.')
        try: float(formatted_price)
        except ValueError: return messagebox.showerror("Erro", "O Preço deve ser numérico (Ex: 10.50)", parent=self.root)
        
        try: 
            current_qty = int(self.var_qty.get())
            if current_qty < 0: raise ValueError
        except ValueError: 
            return messagebox.showerror("Erro", "A Quantidade deve ser um número inteiro igual ou maior que zero.", parent=self.root)

        try: 
            min_stock = int(self.var_min_stock.get())
            if min_stock < 0: raise ValueError
        except ValueError: 
            return messagebox.showerror("Erro", "O Estoque Mínimo deve ser um número inteiro igual ou maior que zero.", parent=self.root)

        if current_qty == 0:
            self.var_status.set("Inativo")
        elif current_qty > 0 and self.var_status.get() == "Inativo":
            self.var_status.set("Ativo")

        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                
                cur.execute("SELECT product_id, status FROM product WHERE name=?", (self.var_name.get().upper(),))
                row = cur.fetchone()
                
                if row:
                    if row['status'] == 'Excluído':
                        op = messagebox.askyesno("Reativar Produto", "Este produto já existe, mas foi excluído anteriormente.\nDeseja reativá-lo com as novas informações fornecidas?", parent=self.root)
                        if op:
                            self.var_product_id.set(row['product_id'])
                            self.update()
                        return
                    else:
                        return messagebox.showerror("Erro", "Este Produto/Serviço já existe ativo no sistema.", parent=self.root)
                
                cat_id = self.cat_dict.get(self.var_category.get())
                sup_id = self.sup_dict.get(self.var_supplier.get())

                cur.execute("INSERT INTO product(category_id, supplier_id, name, price, quantity, min_stock, status, type, unit) VALUES(?,?,?,?,?,?,?,?,?)", (
                    cat_id, sup_id, self.var_name.get().upper(), float(formatted_price), current_qty, min_stock, self.var_status.get(), self.var_type.get(), self.var_unit.get()
                ))
            messagebox.showinfo("Sucesso", "Item salvo com sucesso", parent=self.root)
            self.clear()
            self.show()
        except sqlite3.Error as ex: 
            messagebox.showerror("Erro de Banco", f"Falha ao salvar:\n{str(ex)}", parent=self.root)

    def show(self):
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("""
                    SELECT p.product_id, 
                           IFNULL(c.name, 'Sem Categoria') as category, 
                           IFNULL(s.name, 'Sem Fornecedor') as supplier, 
                           p.name, p.price, p.quantity, p.min_stock, p.status, p.type, p.unit 
                    FROM product p
                    LEFT JOIN category c ON p.category_id = c.category_id
                    LEFT JOIN supplier s ON p.supplier_id = s.supplier_id
                    WHERE p.status != 'Excluído'
                """)
                rows = cur.fetchall()
                self.product_table.delete(*self.product_table.get_children())
                for row in rows: 
                    clean_values = ["" if x is None else x for x in row]
                    self.product_table.insert('', END, values=tuple(clean_values))
        except sqlite3.Error as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def get_data(self, ev):
        f = self.product_table.focus()
        content = (self.product_table.item(f))
        row = content['values']
        if row:
            self.var_product_id.set(row[0])
            self.var_category.set(row[1])
            self.var_supplier.set(row[2])
            self.var_name.set(row[3])
            self.var_price.set(row[4])
            self.var_qty.set(row[5])
            self.var_min_stock.set(row[6])
            self.var_status.set(row[7])
            self.var_type.set(row[8])
            self.var_unit.set(row[9])

    def update(self):
        if self.var_product_id.get() == "": return messagebox.showerror("Erro", "Selecione um item na tabela", parent=self.root)
        
        formatted_price = self.var_price.get().replace(',', '.')
        try: float(formatted_price)
        except ValueError: return messagebox.showerror("Erro", "O Preço deve ser numérico", parent=self.root)
        
        try: 
            current_qty = int(self.var_qty.get())
            if current_qty < 0: raise ValueError
        except ValueError: 
            return messagebox.showerror("Erro", "A Quantidade deve ser um número inteiro igual ou maior que zero.", parent=self.root)

        try: 
            min_stock = int(self.var_min_stock.get())
            if min_stock < 0: raise ValueError
        except ValueError: 
            return messagebox.showerror("Erro", "O Estoque Mínimo deve ser um número inteiro igual ou maior que zero.", parent=self.root)

        if current_qty == 0:
            self.var_status.set("Inativo")
        elif current_qty > 0 and self.var_status.get() == "Inativo":
            self.var_status.set("Ativo")

        try:
            with get_db() as con:
                cur = con.cursor()
                cat_id = self.cat_dict.get(self.var_category.get())
                sup_id = self.sup_dict.get(self.var_supplier.get())

                cur.execute("UPDATE product SET category_id=?, supplier_id=?, name=?, price=?, quantity=?, min_stock=?, status=?, type=?, unit=? WHERE product_id=?", (
                    cat_id, sup_id, self.var_name.get().upper(), float(formatted_price), current_qty, min_stock, self.var_status.get(), self.var_type.get(), self.var_unit.get(), self.var_product_id.get()
                ))
            messagebox.showinfo("Sucesso", "Item atualizado", parent=self.root)
            self.show()
        except sqlite3.Error as ex:
            messagebox.showerror("Erro de Banco", f"Falha ao atualizar:\n{str(ex)}", parent=self.root)

    def delete(self):
        if self.var_product_id.get() == "": return messagebox.showerror("Erro", "Selecione um item na tabela", parent=self.root)
        op = messagebox.askyesno("Confirmar", "Deseja excluir este item?\nEle será ocultado da lista, mas mantido em faturamentos antigos.", parent=self.root)
        if op:
            try:
                with get_db() as con:
                    cur = con.cursor()
                    cur.execute("UPDATE product SET status='Excluído' WHERE product_id=?", (self.var_product_id.get(),))
                messagebox.showinfo("Sucesso", "Item excluído do catálogo", parent=self.root)
                self.clear()
            except sqlite3.Error as ex:
                messagebox.showerror("Erro de Banco", f"Falha ao excluir:\n{str(ex)}", parent=self.root)

    def clear(self):
        if self.cat_list: self.var_category.set(self.cat_list[0])
        if self.sup_list: self.var_supplier.set(self.sup_list[0])
        self.var_name.set("")
        self.var_price.set("")
        self.var_qty.set("")
        self.var_min_stock.set("5")
        self.var_product_id.set("")
        self.search_var.set("")
        self.var_status.set("Ativo")
        self.var_type.set("Peça")
        self.var_unit.set("UN")
        self.show()

    def search(self, ev=None):
        try:
            term = self.search_var.get().strip()
            if term == "":
                self.show()
                return
            clean_term = normalize(term)
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("""
                    SELECT p.product_id, 
                           IFNULL(c.name, 'Sem Categoria') as category, 
                           IFNULL(s.name, 'Sem Fornecedor') as supplier, 
                           p.name, p.price, p.quantity, p.min_stock, p.status, p.type, p.unit 
                    FROM product p
                    LEFT JOIN category c ON p.category_id = c.category_id
                    LEFT JOIN supplier s ON p.supplier_id = s.supplier_id
                    WHERE p.status != 'Excluído'
                """)
                rows = cur.fetchall()
                self.product_table.delete(*self.product_table.get_children())
                for row in rows:
                    search_text = f"{row['category']} {row['supplier']} {row['name']}" 
                    if clean_term in normalize(search_text):
                        clean_values = ["" if x is None else x for x in row]
                        self.product_table.insert('', END, values=tuple(clean_values))
        except sqlite3.Error as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

if __name__ == "__main__":
    root = Tk()
    obj = ProductClass(root)
    root.mainloop()