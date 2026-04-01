from tkinter import *
from tkinter import ttk, messagebox
import sqlite3

from config import get_db, normalize

class SupplierClass:
    def __init__(self, root, callback_update=None):
        self.root = root
        self.root.geometry("1100x600+150+80") 
        self.root.title("GarageOS Manager - Gestão de Fornecedores")
        self.callback_update = callback_update
        
        self.bg_color = "#F5F6FA"
        self.primary_color = "#D32F2F"
        self.secondary_color = "#2C3E50"
        
        self.root.config(bg=self.bg_color)
        self.root.resizable(False, False)
        self.root.focus_force()

        self.search_var = StringVar()
        self.var_supplier_id = StringVar()
        self.var_name = StringVar()
        self.var_contact = StringVar()
        
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background=self.secondary_color, foreground="white")
        style.map("Treeview", background=[('selected', self.primary_color)])

        sup_frame = Frame(self.root, bd=2, relief=SOLID, bg="white")
        sup_frame.place(x=10, y=10, width=400, height=570)
        
        title = Label(sup_frame, text=" Detalhes do Fornecedor", font=("Segoe UI", 14, "bold"), bg=self.secondary_color, fg="white", anchor="w")
        title.place(x=0, y=0, relwidth=1, height=35)

        Label(sup_frame, text="ID (Auto):", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=60)
        Entry(sup_frame, textvariable=self.var_supplier_id, font=("Segoe UI", 12), bg="lightgray", state='readonly', bd=1, relief=SOLID, justify=CENTER).place(x=130, y=60, width=80)
        
        Label(sup_frame, text="Nome:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=110)
        Entry(sup_frame, textvariable=self.var_name, font=("Segoe UI", 12), bg="lightyellow", bd=1, relief=SOLID).place(x=130, y=110, width=250)
        
        Label(sup_frame, text="Contato:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=160)
        Entry(sup_frame, textvariable=self.var_contact, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID).place(x=130, y=160, width=250)
        
        Label(sup_frame, text="Descrição:", font=("Segoe UI", 11, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=210)
        self.txt_desc = Text(sup_frame, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID)
        self.txt_desc.place(x=20, y=240, width=360, height=90)
        
        Button(sup_frame, text="Salvar", command=self.add, font=("Segoe UI", 12, "bold"), bg="#27AE60", fg="white", cursor="hand2", bd=0).place(x=20, y=360, width=170, height=40)
        Button(sup_frame, text="Atualizar", command=self.update, font=("Segoe UI", 12, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0).place(x=210, y=360, width=170, height=40)
        Button(sup_frame, text="Excluir", command=self.delete, font=("Segoe UI", 12, "bold"), bg="#E74C3C", fg="white", cursor="hand2", bd=0).place(x=20, y=410, width=170, height=40)
        Button(sup_frame, text="Limpar", command=self.clear, font=("Segoe UI", 12, "bold"), bg="#95A5A6", fg="white", cursor="hand2", bd=0).place(x=210, y=410, width=170, height=40)

        search_frame = LabelFrame(self.root, text="Busca Inteligente (Nome, Contato ou Descrição)", font=("Segoe UI", 11, "bold"), bd=2, relief=RIDGE, bg=self.bg_color, fg=self.secondary_color)
        search_frame.place(x=420, y=5, width=660, height=70)

        txt_search = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID)
        txt_search.place(x=15, y=10, width=480, height=28)
        txt_search.bind("<KeyRelease>", self.search)

        Button(search_frame, command=self.search, text="Buscar", font=("Segoe UI", 10, "bold"), bg=self.secondary_color, fg="white", cursor="hand2", bd=0).place(x=510, y=10, width=130, height=28)

        sup_frame_tv = Frame(self.root, bd=2, relief=SOLID)
        sup_frame_tv.place(x=420, y=90, width=660, height=490)

        scroll_y = Scrollbar(sup_frame_tv, orient=VERTICAL)
        scroll_x = Scrollbar(sup_frame_tv, orient=HORIZONTAL)
        
        self.supplier_table = ttk.Treeview(sup_frame_tv, columns=("supplier_id", "name", "contact", "description"), yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.supplier_table.xview)
        scroll_y.config(command=self.supplier_table.yview)
        
        self.supplier_table.heading("supplier_id", text="ID")
        self.supplier_table.heading("name", text="Nome do Fornecedor")
        self.supplier_table.heading("contact", text="Contato")
        self.supplier_table.heading("description", text="Descrição")
        self.supplier_table["show"] = "headings"
        
        self.supplier_table.column("supplier_id", width=40, anchor=CENTER)
        self.supplier_table.column("name", width=200)
        self.supplier_table.column("contact", width=120)
        self.supplier_table.column("description", width=280)
        
        self.supplier_table.pack(fill=BOTH, expand=1)
        self.supplier_table.bind("<ButtonRelease-1>", self.get_data)
        
        self.root.protocol("WM_DELETE_WINDOW", self.close_window)
        self.show()

    def close_window(self):
        if self.callback_update:
            self.callback_update() 
        self.root.destroy()

    def add(self):
        if self.var_name.get() == "":
            return messagebox.showerror("Erro", "O Nome do fornecedor é obrigatório", parent=self.root)
        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("INSERT INTO supplier (name, contact, description) VALUES(?,?,?)", (
                    self.var_name.get(), self.var_contact.get(), self.txt_desc.get('1.0', END).strip(),
                ))
            messagebox.showinfo("Sucesso", "Fornecedor adicionado com sucesso", parent=self.root)
            self.clear()
            self.show()
        except sqlite3.Error as ex:
            messagebox.showerror("Erro de Banco", f"Erro: {str(ex)}")

    def show(self):
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("SELECT * FROM supplier")
                rows = cur.fetchall()
                self.supplier_table.delete(*self.supplier_table.get_children())
                for row in rows:
                    clean_values = ["" if x is None else x for x in row]
                    self.supplier_table.insert('', END, values=clean_values)
        except Exception as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def get_data(self, ev):
        f = self.supplier_table.focus()
        content = (self.supplier_table.item(f))
        row = content['values']
        if row:
            self.var_supplier_id.set(row[0])
            self.var_name.set(row[1])
            self.var_contact.set(row[2])
            self.txt_desc.delete('1.0', END)
            self.txt_desc.insert(END, row[3])

    def update(self):
        if self.var_supplier_id.get() == "":
            return messagebox.showerror("Erro", "Selecione um fornecedor na lista", parent=self.root)
        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("UPDATE supplier SET name=?, contact=?, description=? WHERE supplier_id=?", (
                    self.var_name.get(), self.var_contact.get(), self.txt_desc.get('1.0', END).strip(), self.var_supplier_id.get(),
                ))
            messagebox.showinfo("Sucesso", "Fornecedor atualizado com sucesso", parent=self.root)
            self.show()
        except sqlite3.Error as ex:
            messagebox.showerror("Erro de Banco", f"Erro: {str(ex)}")

    def delete(self):
        if self.var_supplier_id.get() == "":
            return messagebox.showerror("Erro", "Selecione um fornecedor na lista", parent=self.root)
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("SELECT name FROM supplier WHERE supplier_id=?", (self.var_supplier_id.get(),))
                row = cur.fetchone()
                if not row:
                    return
                sup_name = row['name']
                
            op = messagebox.askyesno("Confirmar", f"Deseja realmente excluir o fornecedor '{sup_name}'?", parent=self.root)
            if op:
                with get_db() as con:
                    cur = con.cursor()
                    cur.execute("DELETE FROM supplier WHERE supplier_id=?", (self.var_supplier_id.get(),))
                messagebox.showinfo("Excluído", "Fornecedor excluído com sucesso!", parent=self.root)
                self.clear()
        except sqlite3.Error as ex:
            messagebox.showerror("Erro de Banco", f"Erro: {str(ex)}")

    def clear(self):
        self.var_supplier_id.set("")
        self.var_name.set("")
        self.var_contact.set("")
        self.txt_desc.delete('1.0', END)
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
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("SELECT * FROM supplier")
                rows = cur.fetchall()
                self.supplier_table.delete(*self.supplier_table.get_children())
                for row in rows:
                    search_text = f"{row['name']} {row['contact']} {row['description']}"
                    if clean_term in normalize(search_text):
                        clean_values = ["" if x is None else x for x in row]
                        self.supplier_table.insert('', END, values=clean_values)
        except Exception as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

if __name__ == "__main__":
    root = Tk()
    obj = SupplierClass(root)
    root.mainloop()