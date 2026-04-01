from tkinter import *
from tkinter import ttk, messagebox
import sqlite3
import re

from config import get_db, normalize

class ClientClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x600+150+80") 
        self.root.title("GarageOS Manager - Gestão de Clientes")
        
        self.bg_color = "#F5F6FA"
        self.primary_color = "#D32F2F"
        self.secondary_color = "#2C3E50"
        
        self.root.config(bg=self.bg_color)
        self.root.resizable(False, False)
        self.root.focus_force()

        self.search_var = StringVar()
        self.client_id_var = StringVar()
        self.name_var = StringVar()
        self.contact_var = StringVar()
        self.doc_var = StringVar()

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background=self.secondary_color, foreground="white")
        style.map("Treeview", background=[('selected', self.primary_color)])

        search_frame = LabelFrame(self.root, text="Pesquisa Inteligente (Nome, Contato ou CPF)", font=("Segoe UI", 11, "bold"), bd=2, relief=RIDGE, bg=self.bg_color, fg=self.secondary_color)
        search_frame.place(x=250, y=15, width=600, height=70)

        txt_search = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID)
        txt_search.place(x=15, y=10, width=400, height=28)
        txt_search.bind("<KeyRelease>", self.search)

        btn_search = Button(search_frame, command=self.search, text="Pesquisar", font=("Segoe UI", 11, "bold"), bg=self.secondary_color, fg="white", cursor="hand2", bd=0)
        btn_search.place(x=430, y=10, width=150, height=28)

        title = Label(self.root, text=" Detalhes do Cliente", font=("Segoe UI", 14, "bold"), bg=self.secondary_color, fg="white", anchor="w")
        title.place(x=0, y=100, relwidth=1, height=35) 

        Label(self.root, text="Nome do Cliente:", font=("Segoe UI", 12, "bold"), bg=self.bg_color, fg=self.secondary_color).place(x=50, y=150)
        Entry(self.root, textvariable=self.name_var, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID).place(x=190, y=150, width=320)

        Label(self.root, text="Contato (Tel):", font=("Segoe UI", 12, "bold"), bg=self.bg_color, fg=self.secondary_color).place(x=550, y=150)
        Entry(self.root, textvariable=self.contact_var, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID).place(x=670, y=150, width=220)

        Label(self.root, text="CPF / CNPJ:", font=("Segoe UI", 12, "bold"), bg=self.bg_color, fg=self.secondary_color).place(x=50, y=200)
        Entry(self.root, textvariable=self.doc_var, font=("Segoe UI", 12), bg="lightyellow", bd=1, relief=SOLID).place(x=190, y=200, width=320)

        Label(self.root, text="Endereço:", font=("Segoe UI", 12, "bold"), bg=self.bg_color, fg=self.secondary_color).place(x=550, y=200)
        self.txt_address = Text(self.root, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID)
        self.txt_address.place(x=670, y=200, width=380, height=60)
        
        Button(self.root, text="Salvar", command=self.add, font=("Segoe UI", 12, "bold"), bg="#27AE60", fg="white", cursor="hand2", bd=0).place(x=600, y=280, width=100, height=35)
        Button(self.root, text="Atualizar", command=self.update, font=("Segoe UI", 12, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0).place(x=710, y=280, width=100, height=35)
        Button(self.root, text="Excluir", command=self.delete, font=("Segoe UI", 12, "bold"), bg="#E74C3C", fg="white", cursor="hand2", bd=0).place(x=820, y=280, width=100, height=35)
        Button(self.root, text="Limpar", command=self.clear, font=("Segoe UI", 12, "bold"), bg="#95A5A6", fg="white", cursor="hand2", bd=0).place(x=930, y=280, width=100, height=35)

        table_frame = Frame(self.root, bd=2, relief=SOLID, bg="white")
        table_frame.place(x=10, y=340, relwidth=0.98, height=250) 

        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        scroll_x = Scrollbar(table_frame, orient=HORIZONTAL)
        
        self.client_table = ttk.Treeview(table_frame, columns=("client_id", "name", "contact", "cpf_cnpj", "address"), yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.client_table.xview)
        scroll_y.config(command=self.client_table.yview)
        
        self.client_table.heading("client_id", text="ID")
        self.client_table.heading("name", text="Nome")
        self.client_table.heading("contact", text="Contato")
        self.client_table.heading("cpf_cnpj", text="CPF / CNPJ")
        self.client_table.heading("address", text="Endereço")
        self.client_table["show"] = "headings"
        
        self.client_table.column("client_id", width=50, anchor=CENTER)
        self.client_table.column("name", width=250)
        self.client_table.column("contact", width=120)
        self.client_table.column("cpf_cnpj", width=150)
        self.client_table.column("address", width=350)
        self.client_table.pack(fill=BOTH, expand=1)
        self.client_table.bind("<ButtonRelease-1>", self.get_data)
        
        self.client_table.bind("<Button-3>", self.show_menu)
        
        self.show()

    def show_menu(self, event):
        f = self.client_table.focus()
        content = self.client_table.item(f)
        row = content.get('values')
        if row:
            menu = Menu(self.root, tearoff=0, font=("Segoe UI", 11))
            menu.add_command(label="Ver Histórico de OS deste Cliente", command=lambda: self.open_history(row[1]))
            menu.tk_popup(event.x_root, event.y_root)

    def open_history(self, search_term):
        from os_history import HistoryOSClass
        self.new_win = Toplevel(self.root)
        self.new_obj = HistoryOSClass(self.new_win, search_term=search_term)

    def validate_doc(self, doc):
        if doc is None or str(doc).strip() == "" or str(doc).strip() == "None": 
            return True, None
        
        doc_numbers = re.sub(r'\D', '', str(doc))
        # ... resto do código continua igual ...
        
        if len(doc_numbers) == 11:
            if doc_numbers == doc_numbers[0] * 11:
                return False, doc_numbers
            sum_val = sum(int(doc_numbers[i]) * (10 - i) for i in range(9))
            digit_1 = 11 - (sum_val % 11)
            if digit_1 >= 10: digit_1 = 0
            if int(doc_numbers[9]) != digit_1: return False, doc_numbers
            sum_val = sum(int(doc_numbers[i]) * (11 - i) for i in range(10))
            digit_2 = 11 - (sum_val % 11)
            if digit_2 >= 10: digit_2 = 0
            if int(doc_numbers[10]) != digit_2: return False, doc_numbers
            return True, doc_numbers

        elif len(doc_numbers) == 14:
            if doc_numbers == doc_numbers[0] * 14:
                return False, doc_numbers
            weights_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
            sum_val = sum(int(doc_numbers[i]) * weights_1[i] for i in range(12))
            digit_1 = 11 - (sum_val % 11)
            if digit_1 >= 10: digit_1 = 0
            if int(doc_numbers[12]) != digit_1: return False, doc_numbers
            weights_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
            sum_val = sum(int(doc_numbers[i]) * weights_2[i] for i in range(13))
            digit_2 = 11 - (sum_val % 11)
            if digit_2 >= 10: digit_2 = 0
            if int(doc_numbers[13]) != digit_2: return False, doc_numbers
            return True, doc_numbers
            
        return False, doc_numbers

    def add(self):
        if self.name_var.get() == "": return messagebox.showerror("Erro", "O Nome é obrigatório", parent=self.root)
        is_valid, doc = self.validate_doc(self.doc_var.get())
        if not is_valid: return messagebox.showerror("Erro", "CPF ou CNPJ inválido!", parent=self.root)

        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("INSERT INTO client (name, contact, cpf_cnpj, address) VALUES(?,?,?,?)", (
                    self.name_var.get(), self.contact_var.get(), doc, self.txt_address.get('1.0', END).strip(),
                ))
            messagebox.showinfo("Sucesso", "Cliente adicionado com sucesso", parent=self.root)
            self.clear()
        except sqlite3.Error as ex:
            messagebox.showerror("Erro de Banco", f"Erro: {str(ex)}", parent=self.root)

    def show(self):
        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("SELECT * FROM client")
                rows = cur.fetchall()
                self.client_table.delete(*self.client_table.get_children())
                for row in rows: 
                    clean_values = ["" if x is None else x for x in row]
                    self.client_table.insert('', END, values=clean_values)
        except Exception as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def get_data(self, ev):
        f = self.client_table.focus()
        content = (self.client_table.item(f))
        row = content['values']
        if row:
            self.client_id_var.set(row[0])
            self.name_var.set(row[1])
            self.contact_var.set(row[2])
            
            # Correção do Zero Inicial
            doc_val = str(row[3]) if row[3] is not None and str(row[3]) != "None" else ""
            if doc_val != "":
                if len(doc_val) < 11:
                    doc_val = doc_val.zfill(11) 
                elif len(doc_val) > 11 and len(doc_val) < 14:
                    doc_val = doc_val.zfill(14) 
            
            self.doc_var.set(doc_val)
            
            self.txt_address.delete('1.0', END)
            self.txt_address.insert(END, row[4])

    def update(self):
        if self.client_id_var.get() == "": return messagebox.showerror("Erro", "Selecione um cliente na tabela", parent=self.root)
        is_valid, doc = self.validate_doc(self.doc_var.get())
        if not is_valid: return messagebox.showerror("Erro", "CPF ou CNPJ inválido!", parent=self.root)

        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("UPDATE client SET name=?, contact=?, cpf_cnpj=?, address=? WHERE client_id=?", (
                    self.name_var.get(), self.contact_var.get(), doc, self.txt_address.get('1.0', END).strip(), self.client_id_var.get(),
                ))
            messagebox.showinfo("Sucesso", "Cliente atualizado com sucesso", parent=self.root)
            self.show()
        except sqlite3.Error as ex:
            messagebox.showerror("Erro de Banco", f"Erro: {str(ex)}", parent=self.root)

    def delete(self):
        if self.client_id_var.get() == "": return messagebox.showerror("Erro", "Selecione um cliente na tabela", parent=self.root)
        op = messagebox.askyesno("Confirmar", "Tem a certeza que deseja excluir este cliente?", parent=self.root)
        if op:
            try:
                with get_db() as con:
                    cur = con.cursor()
                    cur.execute("DELETE FROM client WHERE client_id=?", (self.client_id_var.get(),))
                messagebox.showinfo("Excluído", "Cliente excluído com sucesso", parent=self.root)
                self.clear()
            except sqlite3.Error:
                messagebox.showerror("Erro", "Não foi possível excluir (pode haver registros dependentes).", parent=self.root)

    def clear(self):
        self.client_id_var.set("")
        self.name_var.set("")
        self.contact_var.set("")
        self.doc_var.set("")
        self.txt_address.delete('1.0', END)
        self.search_var.set("")
        self.show()

    def search(self, ev=None):
        try:
            term = self.search_var.get().strip()
            if term == "":
                self.show()
                return
            clean_term = normalize(term)
            with get_db() as con:
                cur = con.cursor()
                cur.execute("SELECT * FROM client")
                rows = cur.fetchall()
                self.client_table.delete(*self.client_table.get_children())
                for row in rows:
                    row_text = f"{row['name']} {row['contact']} {row['cpf_cnpj']}"
                    if clean_term in normalize(row_text):
                        clean_values = ["" if x is None else x for x in row]
                        self.client_table.insert('', END, values=clean_values)
        except Exception as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

if __name__ == "__main__":
    root = Tk()
    obj = ClientClass(root)
    root.mainloop()