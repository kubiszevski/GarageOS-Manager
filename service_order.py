from tkinter import *
from tkinter import ttk, messagebox
import sqlite3
import time
import os
from fpdf import FPDF

from config import get_db, normalize, OS_FOLDER

class ServiceOrderClass:
    def __init__(self, root, load_order_id=None): 
        self.root = root
        self.root.geometry("1350x700+10+10")
        self.root.title("GarageOS Manager - Ordem de Serviço")
        self.root.resizable(False, False)
        
        self.bg_color = "#F5F6FA"
        self.primary_color = "#D32F2F"
        self.secondary_color = "#2C3E50"
        self.root.config(bg=self.bg_color)
        
        self.cart_list = []
        self.is_printed = 0
        self.current_pdf_path = ""
        self.total_order = 0.0 

        title = Label(self.root, text="Emissão de Ordem de Serviço (OS)", font=("Segoe UI", 25, "bold"), bg=self.secondary_color, fg="white", anchor="w", padx=20)
        title.place(x=0, y=0, relwidth=1, height=60)

        self.lbl_clock = Label(self.root, text="Bem-vindo | Data: DD:MM:YYYY | Hora: HH:MM:SS", font=("Segoe UI", 13), bg="#34495E", fg="white")
        self.lbl_clock.place(x=0, y=60, relwidth=1, height=30)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background=self.secondary_color, foreground="white")
        style.map("Treeview", background=[('selected', self.primary_color)])

        os_frame = Frame(self.root, bd=3, relief=RIDGE, bg="white")
        os_frame.place(x=10, y=100, width=400, height=580)
        Label(os_frame, text="Detalhes da OS", font=("Segoe UI", 14, "bold"), bg=self.secondary_color, fg="white").pack(side=TOP, fill=X)

        self.var_order_id = StringVar()
        self.var_client_id = StringVar() 
        self.var_client = StringVar()    
        self.var_vehicle_id = StringVar() 
        self.var_vehicle = StringVar()    
        self.var_operational_status = StringVar()
        self.var_financial_status = StringVar()
        
        self.vehicle_list = ["Selecione um Cliente Primeiro"]

        Label(os_frame, text="Nº OS:", font=("Segoe UI", 12, "bold"), bg="white", fg=self.primary_color).place(x=10, y=35)
        Entry(os_frame, textvariable=self.var_order_id, font=("Segoe UI", 12, "bold"), bg="lightyellow", justify=CENTER).place(x=65, y=35, width=50)
        
        Button(os_frame, text="Carregar", command=self.load_existing_order, font=("Segoe UI", 10, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0).place(x=125, y=35, width=75, height=25)
        Button(os_frame, text="Limpar", command=self.clear_all, font=("Segoe UI", 10, "bold"), bg="#95A5A6", fg="white", cursor="hand2", bd=0).place(x=205, y=35, width=70, height=25)
        Button(os_frame, text="Histórico", command=self.open_history, font=("Segoe UI", 10, "bold"), bg="#E67E22", fg="white", cursor="hand2", bd=0).place(x=280, y=35, width=80, height=25)

        Label(os_frame, text="Cliente:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=10, y=65)
        Entry(os_frame, textvariable=self.var_client, font=("Segoe UI", 11), bg="#ECF0F1", state='readonly', bd=1, relief=SOLID).place(x=10, y=85, width=280, height=28)
        Button(os_frame, text="🔍 Buscar", command=self.open_client_search, font=("Segoe UI", 10, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0).place(x=300, y=85, width=80, height=28)

        Label(os_frame, text="Veículo (Placa):", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=10, y=115)
        self.cmb_vehicle = ttk.Combobox(os_frame, textvariable=self.var_vehicle, values=self.vehicle_list, state='readonly', font=("Segoe UI", 11))
        self.cmb_vehicle.place(x=10, y=135, width=370)
        self.cmb_vehicle.bind("<<ComboboxSelected>>", self.update_vehicle_id)

        Label(os_frame, text="Status Operacional:", font=("Segoe UI", 10, "bold"), bg="white").place(x=10, y=165)
        cmb_op_status = ttk.Combobox(os_frame, textvariable=self.var_operational_status, values=("Rascunho", "Orçamento", "Aprovado", "Execução", "Finalizada"), state='readonly', font=("Segoe UI", 10))
        cmb_op_status.place(x=10, y=185, width=180)
        cmb_op_status.current(0)

        Label(os_frame, text="Status Financeiro:", font=("Segoe UI", 10, "bold"), bg="white").place(x=200, y=165)
        cmb_fin_status = ttk.Combobox(os_frame, textvariable=self.var_financial_status, values=("Pendente", "Pago"), state='readonly', font=("Segoe UI", 10))
        cmb_fin_status.place(x=200, y=185, width=180)
        cmb_fin_status.current(0)

        Label(os_frame, text="Descrição do Serviço (Visível no PDF):", font=("Segoe UI", 10, "bold"), bg="white").place(x=10, y=220)
        self.txt_description = Text(os_frame, font=("Segoe UI", 10), bg="#F8F9FA", bd=2, relief=GROOVE)
        self.txt_description.place(x=10, y=240, width=370, height=75)

        Label(os_frame, text="Observação do Cliente (Visível no PDF):", font=("Segoe UI", 10, "bold"), bg="white").place(x=10, y=325)
        self.txt_notes = Text(os_frame, font=("Segoe UI", 10), bg="#F8F9FA", bd=2, relief=GROOVE)
        self.txt_notes.place(x=10, y=345, width=370, height=75)

        Label(os_frame, text="Observação Interna (Apenas no Sistema):", font=("Segoe UI", 10, "bold"), bg="white", fg=self.primary_color).place(x=10, y=430)
        self.txt_internal_notes = Text(os_frame, font=("Segoe UI", 10), bg="#FDEDEC", bd=2, relief=GROOVE)
        self.txt_internal_notes.place(x=10, y=450, width=370, height=85)

        product_frame = Frame(self.root, bd=3, relief=RIDGE, bg="white")
        product_frame.place(x=420, y=100, width=450, height=580)
        Label(product_frame, text="Peças e Mão de Obra", font=("Segoe UI", 14, "bold"), bg=self.secondary_color, fg="white").pack(side=TOP, fill=X)
        
        self.var_search = StringVar()
        search_frame = Frame(product_frame, bd=0, bg="white")
        search_frame.place(x=5, y=35, width=430, height=50)
        Label(search_frame, text="Pesquisar:", font=("Segoe UI", 11, "bold"), bg="white").place(x=5, y=10)
        txt_search_prod = Entry(search_frame, textvariable=self.var_search, font=("Segoe UI", 11), bg="#F5F6FA", bd=1, relief=SOLID)
        txt_search_prod.place(x=85, y=10, width=250, height=25)
        txt_search_prod.bind("<KeyRelease>", self.search_product) 
        Button(search_frame, text="Todos", command=self.show_products, font=("Segoe UI", 10, "bold"), bg="#34495E", fg="white", cursor="hand2", bd=0).place(x=345, y=10, width=80, height=25)

        table_frame = Frame(product_frame, bd=1, relief=SOLID)
        table_frame.place(x=5, y=70, width=430, height=370)
        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        scroll_x = Scrollbar(table_frame, orient=HORIZONTAL)
        
        self.product_table = ttk.Treeview(table_frame, columns=("product_id", "category", "name", "price", "quantity", "type"), displaycolumns=("product_id", "category", "name", "price", "quantity"), yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.product_table.xview)
        scroll_y.config(command=self.product_table.yview)
        
        self.product_table.heading("product_id", text="ID")
        self.product_table.heading("category", text="Categoria")
        self.product_table.heading("name", text="Descrição")
        self.product_table.heading("price", text="Preço")
        self.product_table.heading("quantity", text="Estoque")
        self.product_table["show"] = "headings"
        
        self.product_table.column("product_id", width=30, anchor=CENTER) 
        self.product_table.column("category", width=100)
        self.product_table.column("name", width=150)
        self.product_table.column("price", width=60, anchor=CENTER)
        self.product_table.column("quantity", width=60, anchor=CENTER)
        
        self.product_table.pack(fill=BOTH, expand=1)
        self.product_table.bind("<ButtonRelease-1>", self.get_product_data)

        self.var_product_id = StringVar()
        self.var_pname = StringVar()
        self.var_price = StringVar()
        self.var_qty = StringVar()
        self.var_stock = StringVar()
        self.var_type = StringVar()

        add_frame = Frame(product_frame, bd=2, relief=GROOVE, bg="#F5F6FA")
        add_frame.place(x=5, y=450, width=430, height=115)

        Label(add_frame, text="Descrição (Editável)", font=("Segoe UI", 10, "bold"), bg="#F5F6FA", fg=self.secondary_color).place(x=5, y=5)
        Entry(add_frame, textvariable=self.var_pname, font=("Segoe UI", 11), bg="white").place(x=5, y=30, width=180)

        Label(add_frame, text="Preço Unit.", font=("Segoe UI", 10, "bold"), bg="#F5F6FA", fg=self.secondary_color).place(x=195, y=5)
        Entry(add_frame, textvariable=self.var_price, font=("Segoe UI", 11), bg="white").place(x=195, y=30, width=80)

        Label(add_frame, text="Qtde/Horas", font=("Segoe UI", 10, "bold"), bg="#F5F6FA", fg=self.secondary_color).place(x=285, y=5)
        Entry(add_frame, textvariable=self.var_qty, font=("Segoe UI", 11), bg="lightyellow").place(x=285, y=30, width=80)

        self.lbl_stock = Label(add_frame, text="Estoque: [0]", font=("Segoe UI", 10, "bold"), bg="#F5F6FA", fg="#7F8C8D")
        self.lbl_stock.place(x=5, y=75)

        Button(add_frame, text="Limpar", command=self.clear_item, font=("Segoe UI", 10, "bold"), bg="#BDC3C7", fg="black", cursor="hand2", bd=0).place(x=150, y=70, width=80, height=35)
        Button(add_frame, text="Remover", command=self.remove_order_item, font=("Segoe UI", 10, "bold"), bg="#E74C3C", fg="white", cursor="hand2", bd=0).place(x=240, y=70, width=80, height=35)
        Button(add_frame, text="Adicionar", command=self.add_to_order, font=("Segoe UI", 10, "bold"), bg="#27AE60", fg="white", cursor="hand2", bd=0).place(x=330, y=70, width=90, height=35)

        cart_frame = Frame(self.root, bd=3, relief=RIDGE, bg="white")
        cart_frame.place(x=880, y=100, width=450, height=580)
        self.lbl_cart_title = Label(cart_frame, text="Itens da OS [0]", font=("Segoe UI", 14, "bold"), bg=self.secondary_color, fg="white")
        self.lbl_cart_title.pack(side=TOP, fill=X)

        cart_table_frame = Frame(cart_frame, bd=1, relief=SOLID)
        cart_table_frame.place(x=5, y=40, width=430, height=355)
        scroll_y2 = Scrollbar(cart_table_frame, orient=VERTICAL)
        scroll_x2 = Scrollbar(cart_table_frame, orient=HORIZONTAL)
        
        self.cart_table = ttk.Treeview(cart_table_frame, columns=("product_id", "name", "price", "quantity", "subtotal"), yscrollcommand=scroll_y2.set, xscrollcommand=scroll_x2.set)
        scroll_x2.pack(side=BOTTOM, fill=X)
        scroll_y2.pack(side=RIGHT, fill=Y)
        scroll_x2.config(command=self.cart_table.xview)
        scroll_y2.config(command=self.cart_table.yview)
        
        self.cart_table.heading("product_id", text="ID")
        self.cart_table.heading("name", text="Descrição")
        self.cart_table.heading("price", text="Val. Unit")
        self.cart_table.heading("quantity", text="Qtde")
        self.cart_table.heading("subtotal", text="Subtotal")
        self.cart_table["show"] = "headings"

        self.cart_table.column("product_id", width=30, anchor=CENTER) 
        self.cart_table.column("name", width=150)
        self.cart_table.column("price", width=80, anchor=E)
        self.cart_table.column("quantity", width=50, anchor=CENTER)
        self.cart_table.column("subtotal", width=90, anchor=E)

        self.cart_table.pack(fill=BOTH, expand=1)
        self.cart_table.bind("<ButtonRelease-1>", self.get_cart_data)

        total_frame = Frame(cart_frame, bd=2, relief=GROOVE, bg="#F5F6FA")
        total_frame.place(x=5, y=405, width=430, height=160)

        self.var_discount = StringVar(value="0.00")
        self.var_tax = StringVar(value="0.00")
        self.var_other_fees = StringVar(value="0.00")
        
        self.lbl_subtotal = Label(total_frame, text="Subtotal Produtos: R$ 0.00", font=("Segoe UI", 13, "bold"), bg="#F5F6FA", fg=self.secondary_color)
        self.lbl_subtotal.place(x=5, y=5)

        Label(total_frame, text="Desconto (R$):", font=("Segoe UI", 10, "bold"), bg="#F5F6FA").place(x=5, y=35)
        txt_desc = Entry(total_frame, textvariable=self.var_discount, font=("Segoe UI", 11), bg="white")
        txt_desc.place(x=110, y=35, width=80)
        txt_desc.bind("<KeyRelease>", self.update_totals)

        Label(total_frame, text="Imposto (R$):", font=("Segoe UI", 10, "bold"), bg="#F5F6FA").place(x=220, y=35)
        txt_imp = Entry(total_frame, textvariable=self.var_tax, font=("Segoe UI", 11), bg="white")
        txt_imp.place(x=310, y=35, width=80)
        txt_imp.bind("<KeyRelease>", self.update_totals)

        Label(total_frame, text="Outros (R$):", font=("Segoe UI", 10, "bold"), bg="#F5F6FA").place(x=5, y=65)
        txt_out = Entry(total_frame, textvariable=self.var_other_fees, font=("Segoe UI", 11), bg="white")
        txt_out.place(x=110, y=65, width=80)
        txt_out.bind("<KeyRelease>", self.update_totals)

        self.lbl_net_value = Label(total_frame, text="Valor Líquido: R$ 0.00", font=("Segoe UI", 15, "bold"), bg="#F5F6FA", fg="#27AE60")
        self.lbl_net_value.place(x=200, y=60)

        Button(total_frame, text="Salvar OS e Gerar PDF", command=self.generate_order, font=("Segoe UI", 12, "bold"), bg=self.primary_color, fg="white", cursor="hand2", bd=0).place(x=5, y=105, width=200, height=45)
        Button(total_frame, text="Imprimir", command=self.print_order, font=("Segoe UI", 12, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0).place(x=215, y=105, width=100, height=45)
        Button(total_frame, text="Limpar", command=self.clear_all, font=("Segoe UI", 12, "bold"), bg="#95A5A6", fg="white", cursor="hand2", bd=0).place(x=325, y=105, width=95, height=45)

        self.update_date_time()
        self.show_products()

        if load_order_id is not None:
            self.var_order_id.set(str(load_order_id))
            self.load_existing_order()
        else:
            self.generate_next_id()

        self.update_totals() 

    def open_client_search(self):
        from search_modal import ClientSearchModal
        ClientSearchModal(self.root, self.set_client)

    def set_client(self, client_id, name):
        self.var_client_id.set(client_id)    
        self.var_client.set(name)      
        
        self.var_vehicle.set("Selecione um Cliente Primeiro")
        self.var_vehicle_id.set("")
        self.fetch_vehicles()

    def fetch_vehicles(self, event=None):
        client_id = self.var_client_id.get()
        if not client_id:
            self.cmb_vehicle.config(values=["Selecione um Cliente Primeiro"])
            self.var_vehicle.set("Selecione um Cliente Primeiro")
            self.var_vehicle_id.set("")
            return
            
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("SELECT vehicle_id, model, plate FROM vehicle WHERE client_id=?", (client_id,))
                rows = cur.fetchall()
                if rows: 
                    self.vehicle_list = ["Selecione"] + [f"{r['vehicle_id']} | {r['model']} - {r['plate']}" for r in rows]
                else: 
                    self.vehicle_list = ["Nenhum veículo cadastrado"]
                
                self.cmb_vehicle.config(values=self.vehicle_list)
                self.var_vehicle.set(self.vehicle_list[0])
                self.var_vehicle_id.set("")
        except sqlite3.Error as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def update_vehicle_id(self, event=None):
        selection = self.var_vehicle.get()
        if " | " in selection:
            self.var_vehicle_id.set(selection.split(" | ")[0])
        else:
            self.var_vehicle_id.set("")

    def open_history(self):
        from os_history import HistoryOSClass
        self.new_win = Toplevel(self.root)
        self.new_obj = HistoryOSClass(self.new_win, os_callback=self.load_order_from_history)

    def load_order_from_history(self, order_id):
        self.var_order_id.set(str(order_id))
        self.load_existing_order()

    def generate_next_id(self):
        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("SELECT MAX(order_id) FROM service_order")
                row = cur.fetchone()
                next_id = (row[0] + 1) if row[0] != None else 1
                self.var_order_id.set(str(next_id))
        except sqlite3.Error as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def load_existing_order(self):
        order_input = self.var_order_id.get().strip()
        if not order_input.isdigit(): return messagebox.showerror("Erro", "O Nº da OS deve ser numérico.", parent=self.root)
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("SELECT * FROM service_order WHERE order_id=?", (order_input,))
                row_order = cur.fetchone()
                if not row_order: 
                    return messagebox.showerror("Erro", f"Não existe uma OS com o número {order_input}.", parent=self.root)

                self.clear_all(mudar_id=False) 
                
                client_id = row_order['client_id']
                vehicle_id = row_order['vehicle_id']
                self.var_client_id.set(client_id)
                self.var_vehicle_id.set(vehicle_id)
                
                cur.execute("SELECT name FROM client WHERE client_id=?", (client_id,))
                client_data = cur.fetchone()
            
                if client_data:
                    client_name = client_data['name']
                else:
                    client_name = "CLIENTE EXCLUÍDO DO SISTEMA"
                    messagebox.showwarning("Aviso", "O cliente desta OS foi excluído do banco de dados.\nA OS será carregada em modo de leitura.", parent=self.root)
            
                self.var_client.set(client_name)
                
                self.fetch_vehicles()
                for v in self.vehicle_list:
                    if v.startswith(f"{vehicle_id} |"): 
                        self.var_vehicle.set(v)
                        self.var_vehicle_id.set(vehicle_id) 
                        break
                
                self.txt_description.insert('1.0', row_order['service_description'] if row_order['service_description'] else "")
                self.txt_notes.insert('1.0', row_order['notes'] if row_order['notes'] else "")
                self.txt_internal_notes.insert('1.0', row_order['internal_notes'] if row_order['internal_notes'] else "")
                
                self.var_discount.set(row_order['discount'] if row_order['discount'] else "0.00")
                self.var_tax.set(row_order['tax'] if row_order['tax'] else "0.00")
                self.var_other_fees.set(row_order['other_fees'] if row_order['other_fees'] else "0.00")
                self.var_operational_status.set(row_order['operational_status'] if row_order['operational_status'] else "Rascunho")
                self.var_financial_status.set(row_order['financial_status'] if row_order['financial_status'] else "Pendente")
                
                cur.execute("""
                    SELECT i.product_id, i.quantity, i.unit_price, i.subtotal, p.quantity as stock, p.type, p.name 
                    FROM order_item i
                    INNER JOIN product p ON i.product_id = p.product_id
                    WHERE i.order_id=?
                """, (order_input,))
                items = cur.fetchall()
                for item in items:
                    self.cart_list.append([item['product_id'], item['name'], float(item['unit_price']), int(item['quantity']), float(item['subtotal']), item['stock'], item['type']])

                self.show_cart()
                self.update_totals()
                
        except sqlite3.Error as ex: 
            messagebox.showerror("Erro de Banco", f"Falha ao carregar a OS: {str(ex)}", parent=self.root)

    def clean_text(self, text_val): 
        return str(text_val).encode('latin-1', 'replace').decode('latin-1')

    def show_products(self):
        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("""
                    SELECT p.product_id, IFNULL(c.name, 'Sem Categoria') as category, p.name, p.price, p.quantity, p.type 
                    FROM product p
                    LEFT JOIN category c ON p.category_id = c.category_id
                    WHERE p.status NOT LIKE 'Inat%'
                """)
                rows = cur.fetchall()
                self.product_table.delete(*self.product_table.get_children())
                for row in rows: 
                    self.product_table.insert('', END, values=tuple(row))
        except sqlite3.Error as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def search_product(self, ev=None):
        try:
            term = self.var_search.get().strip()
            if term == "":
                self.show_products()
                return
            
            clean_term = normalize(term)
            with get_db() as con:
                cur = con.cursor()
                cur.execute("""
                    SELECT p.product_id, IFNULL(c.name, 'Sem Categoria') as category, p.name, p.price, p.quantity, p.type, IFNULL(s.name, 'Sem Fornecedor') as supplier 
                    FROM product p
                    LEFT JOIN category c ON p.category_id = c.category_id
                    LEFT JOIN supplier s ON p.supplier_id = s.supplier_id
                    WHERE p.status NOT LIKE 'Inat%'
                """)
                rows = cur.fetchall()
                self.product_table.delete(*self.product_table.get_children())
                for row in rows:
                    search_text = f"{row[0]} {row[1]} {row[2]} {row[6]}" 
                    if clean_term in normalize(search_text):
                        self.product_table.insert('', END, values=(row[0], row[1], row[2], row[3], row[4], row[5]))
        except sqlite3.Error as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def get_product_data(self, ev):
        focused = self.product_table.focus()
        content = (self.product_table.item(focused))
        row = content['values']
        if row:
            self.var_product_id.set(row[0])
            self.var_pname.set(row[2])
            self.var_price.set(row[3])
            self.var_stock.set(row[4])
            self.var_type.set(row[5])
            if row[5] == "Serviço":
                self.lbl_stock.config(text="Mão de Obra (Livre)", fg="#27AE60")
                self.var_qty.set('1')
                self.var_stock.set('999999')
            else:
                self.lbl_stock.config(text=f"Estq: [{row[4]}]", fg=self.primary_color)
                self.var_qty.set('1')

    def clear_item(self):
        self.var_product_id.set("")
        self.var_pname.set("")
        self.var_price.set("")
        self.var_qty.set("")
        self.var_stock.set("")
        self.var_type.set("")
        self.lbl_stock.config(text="Estoque: [0]", fg="#7F8C8D")

    def add_to_order(self):
        if self.var_product_id.get() == "": return messagebox.showerror("Erro", "Selecione um produto/serviço", parent=self.root)
        if self.var_qty.get() == "" or not self.var_qty.get().isdigit(): return messagebox.showerror("Erro", "Quantidade inválida", parent=self.root)
        if self.var_type.get() != "Serviço" and int(self.var_qty.get()) > int(self.var_stock.get()): return messagebox.showerror("Erro", "Estoque indisponível", parent=self.root)
        try: calc_price = float(self.var_price.get().replace(',', '.'))
        except ValueError: return messagebox.showerror("Erro", "Preço inválido", parent=self.root)

        calc_qty = int(self.var_qty.get())
        subtotal = round(calc_price * calc_qty, 2)
        edited_name = self.var_pname.get()
        cart_data = [self.var_product_id.get(), edited_name, calc_price, calc_qty, subtotal, self.var_stock.get(), self.var_type.get()]

        is_present = False
        index = 0
        for row in self.cart_list:
            if self.var_product_id.get() == str(row[0]):
                is_present = True
                break
            index += 1

        if is_present:
            op = messagebox.askyesno("Confirmar", "Item já adicionado. Deseja atualizar a quantidade?", parent=self.root)
            if op:
                if self.var_qty.get() == "0": self.cart_list.pop(index)
                else:
                    self.cart_list[index][1] = edited_name
                    self.cart_list[index][2] = calc_price
                    self.cart_list[index][3] = calc_qty
                    self.cart_list[index][4] = round(calc_price * calc_qty, 2)
        else:
            if self.var_qty.get() != "0": self.cart_list.append(cart_data)

        self.show_cart()
        self.update_totals()

    def remove_order_item(self):
        if self.var_product_id.get() == "": return messagebox.showerror("Erro", "Clique no item no carrinho primeiro.", parent=self.root)
        index = 0
        found = False
        for row in self.cart_list:
            if str(row[0]) == self.var_product_id.get():
                found = True
                break
            index += 1
        if found:
            self.cart_list.pop(index)
            self.show_cart()
            self.update_totals()
            self.clear_item()
        else: messagebox.showerror("Erro", "Este item não está no carrinho.", parent=self.root)

    def show_cart(self):
        self.cart_table.delete(*self.cart_table.get_children())
        for row in self.cart_list: self.cart_table.insert('', END, values=(row[0], row[1], f"R$ {row[2]:.2f}", row[3], f"R$ {row[4]:.2f}"))

    def get_cart_data(self, ev):
        focused = self.cart_table.focus()
        content = (self.cart_table.item(focused))
        row = content['values']
        if row:
            self.var_product_id.set(row[0])
            self.var_pname.set(row[1])
            self.var_price.set(row[2].replace("R$ ", ""))
            self.var_qty.set(row[3])
            for item in self.cart_list:
                if str(item[0]) == str(row[0]):
                    self.var_stock.set(item[5])
                    self.var_type.set(item[6])
                    if item[6] == "Serviço": self.lbl_stock.config(text="Mão de Obra", fg="#27AE60")
                    else: self.lbl_stock.config(text=f"Estq: [{item[5]}]", fg=self.primary_color)
                    break

    def update_totals(self, ev=None):
        self.total_order = round(sum(float(row[4]) for row in self.cart_list), 2)
        try:
            desc = round(float(self.var_discount.get().replace(',', '.') or 0), 2)
            imp = round(float(self.var_tax.get().replace(',', '.') or 0), 2)
            out = round(float(self.var_other_fees.get().replace(',', '.') or 0), 2)
        except ValueError: desc = imp = out = 0.0

        self.net_value = round(self.total_order - desc + imp + out, 2)
        self.lbl_subtotal.config(text=f"Subtotal: R$ {self.total_order:.2f}")
        self.lbl_net_value.config(text=f"Líquido: R$ {self.net_value:.2f}")
        self.lbl_cart_title.config(text=f"Itens da OS [{len(self.cart_list)}]")

    def generate_order(self):
        order_input = self.var_order_id.get().strip()
        if not order_input.isdigit(): return messagebox.showerror("Erro", "Nº OS Inválido", parent=self.root)
        target_order_id = int(order_input)

        client_id = self.var_client_id.get()
        vehicle_id = self.var_vehicle_id.get()

        if not client_id or not vehicle_id: 
            return messagebox.showerror("Erro", "Selecione um Cliente e um Veículo usando a Busca", parent=self.root)
        
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("SELECT * FROM service_order WHERE order_id=?", (target_order_id,))
                if cur.fetchone():
                    op = messagebox.askyesno("Atenção", f"A OS Nº {target_order_id} já existe!\nDeseja sobrescrevê-la?", parent=self.root)
                    if not op: return
                    
                    cur.execute("SELECT product_id, quantity FROM order_item WHERE order_id=?", (target_order_id,))
                    old_items = cur.fetchall()
                    for item in old_items:
                        p_id = item['product_id']
                        old_qty = item['quantity']
                        cur.execute("SELECT type, quantity FROM product WHERE product_id=?", (p_id,))
                        prod_info = cur.fetchone()
                        if prod_info and prod_info['type'] != 'Serviço':
                            new_stock = int(prod_info['quantity']) + int(old_qty)
                            cur.execute("UPDATE product SET quantity=?, status='Ativo' WHERE product_id=?", (new_stock, p_id))
                            
                    cur.execute("DELETE FROM order_item WHERE order_id=?", (target_order_id,))
                    cur.execute("DELETE FROM service_order WHERE order_id=?", (target_order_id,))

                current_date = time.strftime("%d/%m/%Y")
                discount_float = float(self.var_discount.get().replace(',', '.') or 0)
                tax_float = float(self.var_tax.get().replace(',', '.') or 0)
                other_fees_float = float(self.var_other_fees.get().replace(',', '.') or 0)
                
                cur.execute("""INSERT INTO service_order (
                    order_id, client_id, vehicle_id, issue_date, service_description, notes, internal_notes, 
                    total_value, discount, tax, other_fees, net_value, operational_status, financial_status
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
                    target_order_id, client_id, vehicle_id, current_date, self.txt_description.get('1.0', END).strip(),
                    self.txt_notes.get('1.0', END).strip(), self.txt_internal_notes.get('1.0', END).strip(),
                    float(self.total_order), discount_float, tax_float, other_fees_float, 
                    float(self.net_value), self.var_operational_status.get(), self.var_financial_status.get()
                ))
                
                for row in self.cart_list:
                    p_id, p_name, p_price, v_qty, subtotal, p_type = row[0], row[1], float(row[2]), int(row[3]), row[4], row[6]
                    cur.execute("INSERT INTO order_item (order_id, product_id, quantity, unit_price, subtotal) VALUES (?,?,?,?,?)", (target_order_id, p_id, v_qty, p_price, subtotal))
                    if p_type != "Serviço":
                        cur.execute("SELECT quantity FROM product WHERE product_id=?", (p_id,))
                        actual_stock = int(cur.fetchone()['quantity'])
                        new_stock = actual_stock - v_qty
                        p_status = "Ativo" if new_stock > 0 else "Inativo"
                        cur.execute("UPDATE product SET quantity=?, status=? WHERE product_id=?", (new_stock, p_status, p_id))
            
            try:
                self.generate_pdf_fpdf(target_order_id)
                messagebox.showinfo("Sucesso", f"Ordem de Serviço Nº {target_order_id} salva e PDF gerado!", parent=self.root)
            except Exception as pdf_ex:
                messagebox.showwarning("Aviso", f"A Ordem de Serviço foi salva no sistema, mas houve um problema ao criar o PDF.\nErro: {str(pdf_ex)}", parent=self.root)

            self.is_printed = 1
            self.show_products()
            
        except sqlite3.Error as ex:
            messagebox.showerror("Erro Crítico", f"Falha ao processar a OS. O banco de dados foi revertido por segurança.\n\nDetalhes: {str(ex)}", parent=self.root)

    def generate_pdf_fpdf(self, order_id):
        client_name = self.var_client.get()
        vehicle_info = self.var_vehicle.get().split(" | ")[1] if " | " in self.var_vehicle.get() else ""
        current_date = time.strftime("%d/%m/%Y")
        
        pdf = FPDF(orientation='P', unit='mm', format='A4')
        pdf.set_auto_page_break(auto=False, margin=0)
        pdf.add_page()
        
        try: pdf.image("images/logo1.png", x=10, y=-7, w=50) 
        except:
            pdf.set_font('Arial', 'B', 20)
            pdf.text(10, 20, "GARAGEOS - GESTÃO AUTOMOTIVA")
            
        pdf.set_font('Arial', 'B', 16); pdf.set_xy(60, 15); pdf.cell(90, 10, self.clean_text("ORDEM DE SERVIÇO"), align='C')
        pdf.set_font('Arial', 'B', 10); pdf.set_xy(150, 12); pdf.cell(20, 5, self.clean_text("Nº"), align='R')
        pdf.set_text_color(255, 0, 0); pdf.cell(25, 5, f"{order_id:06d}", align='R', ln=1); pdf.set_text_color(0, 0, 0)
        pdf.set_font('Arial', 'B', 8); pdf.set_xy(150, 18); pdf.cell(20, 5, self.clean_text("Emissão"), align='R')
        pdf.set_font('Arial', '', 9); pdf.cell(25, 5, f"{current_date}", align='R', ln=1)
        
        pdf.line(10, 28, 200, 28); pdf.line(10, 29, 200, 29)
        pdf.set_y(32); pdf.set_font('Arial', 'B', 11); pdf.cell(0, 6, "CLIENTE", ln=1)
        pdf.set_font('Arial', '', 9)
        if " - " in vehicle_info: car, plate = vehicle_info.split(" - ", 1)
        else: car, plate = vehicle_info, ""
        pdf.set_xy(10, 38); pdf.cell(70, 5, self.clean_text(client_name.upper()), ln=0)
        pdf.cell(120, 5, self.clean_text(f"CARRO: {car.upper()}"), ln=1); pdf.set_x(10); pdf.cell(70, 5, "", ln=0)
        pdf.cell(120, 5, self.clean_text(f"PLACA: {plate.upper()}"), ln=1); pdf.line(10, 49, 200, 49)
        
        pdf.set_y(52); pdf.set_font('Arial', 'B', 11); pdf.cell(0, 6, self.clean_text("DESCRIÇÃO DO SERVIÇO"), ln=1)
        pdf.set_font('Arial', '', 9); desc_service = self.txt_description.get('1.0', END).strip().upper()
        if not desc_service: desc_service = " "
        pdf.set_xy(11, 59); pdf.multi_cell(188, 4, self.clean_text(desc_service))
        pdf.set_draw_color(180, 180, 180); pdf.rect(10, 58, 190, 32); pdf.set_draw_color(0, 0, 0)
        
        pdf.set_y(93); pdf.line(10, 93, 200, 93); pdf.set_font('Arial', 'B', 8)
        pdf.cell(20, 6, self.clean_text("CÓDIGO"), align='C'); pdf.cell(110, 6, self.clean_text("DESCRIÇÃO"), align='C')
        pdf.cell(15, 6, "QTDE.", align='C'); pdf.cell(20, 6, "VALOR UNIT.", align='R'); pdf.cell(25, 6, "SUBTOTAL", align='R', ln=1)
        pdf.line(10, 99, 200, 99)
        
        pdf.set_font('Arial', '', 8); pdf.set_y(100)
        for row in self.cart_list:
            pdf.cell(20, 5, str(row[0]), align='C'); pdf.cell(110, 5, self.clean_text(row[1][:60].upper()), align='C')
            pdf.cell(15, 5, str(row[3]), align='C'); pdf.cell(20, 5, f"{row[2]:.2f}", align='R'); pdf.cell(25, 5, f"{row[4]:.2f}", align='R', ln=1)
            
        pdf.line(10, pdf.get_y()+2, 200, pdf.get_y()+2)
        y_totals = pdf.get_y() + 4; pdf.set_y(y_totals); pdf.set_font('Arial', 'B', 8)
        def draw_total(label, val):
            pdf.set_x(130); pdf.cell(35, 5, label, border=1); pdf.cell(35, 5, f"{val:.2f}", border=1, align='R', ln=1)
            
        draw_total("VALOR TOTAL", round(self.total_order, 2))
        draw_total("DESCONTO", round(float(self.var_discount.get().replace(',', '.') or 0), 2))
        draw_total("IMPOSTO", round(float(self.var_tax.get().replace(',', '.') or 0), 2))
        draw_total("OUTROS", round(float(self.var_other_fees.get().replace(',', '.') or 0), 2))
        draw_total("VALOR LÍQUIDO", round(self.net_value, 2)) 
        
        pdf.set_y(190); pdf.set_font('Arial', 'B', 11); pdf.cell(0, 6, self.clean_text("OBSERVAÇÃO"), ln=1)
        pdf.set_font('Arial', '', 9); obs_client = self.txt_notes.get('1.0', END).strip().upper()
        if not obs_client: obs_client = " "
        pdf.set_xy(11, 197); pdf.multi_cell(188, 4, self.clean_text(obs_client))
        pdf.set_draw_color(180, 180, 180); pdf.rect(10, 196, 190, 40); pdf.set_draw_color(0, 0, 0)
        
        pdf.set_y(255); pdf.set_font('Arial', '', 8)
        
        pdf.cell(85, 5, "________________________________________", ln=0, align='C')
        pdf.cell(20, 5, "", ln=0) 
        pdf.cell(85, 5, "________________________________________", ln=1, align='C')
        
        pdf.cell(85, 5, "ASSINATURA DO CLIENTE", ln=0, align='C')
        pdf.cell(20, 5, "", ln=0) 
        pdf.cell(85, 5, "CARIMBO E ASSINATURA DA EMPRESA", ln=1, align='C')
        
        pdf.set_y(280); pdf.line(10, 279, 200, 279); pdf.cell(50, 5, "NOME DA EMPRESA", align='L')
        pdf.set_x(60); pdf.cell(100, 5, self.clean_text("Rua Presidente Kennedy, nº 1 - Bairro | CIDADE"), align='C')
        pdf.set_x(180); pdf.cell(20, 5, "1/1", align='R', ln=1)
        
        file_name = f"OS_{order_id:06d}.pdf"
        full_path = os.path.join(OS_FOLDER, file_name)
        pdf.output(full_path, 'F')
        self.current_pdf_path = full_path

    def print_order(self):
        if self.is_printed == 1 and self.current_pdf_path:
            try: os.startfile(self.current_pdf_path)
            except Exception as e: messagebox.showerror("Erro", f"Não foi possível abrir o PDF: {e}")
        else: messagebox.showerror("Erro", "Gere a Ordem de Serviço primeiro!", parent=self.root)

    def clear_all(self, mudar_id=True):
        self.cart_list.clear(); self.show_cart(); self.clear_item()
        
        self.var_client_id.set("")
        self.var_client.set("")
        self.var_vehicle_id.set("")
        
        self.vehicle_list = ["Selecione um Cliente Primeiro"]
        self.cmb_vehicle.config(values=self.vehicle_list)
        self.var_vehicle.set("Selecione um Cliente Primeiro")
        
        self.txt_description.delete('1.0', END); self.txt_notes.delete('1.0', END); self.txt_internal_notes.delete('1.0', END)
        self.var_discount.set("0.00"); self.var_tax.set("0.00"); self.var_other_fees.set("0.00")
        self.var_operational_status.set("Rascunho"); self.var_financial_status.set("Pendente")
        if mudar_id: self.generate_next_id()
        self.update_totals(); self.is_printed = 0; self.current_pdf_path = ""

    def update_date_time(self):
        current_time = time.strftime("%H:%M:%S"); current_date = time.strftime("%d/%m/%Y")
        self.lbl_clock.config(text=f"Auto Elétrica | Data: {current_date} | Hora: {current_time}")
        self.lbl_clock.after(1000, self.update_date_time)

if __name__ == "__main__":
    root = Tk()
    obj = ServiceOrderClass(root)
    root.mainloop()