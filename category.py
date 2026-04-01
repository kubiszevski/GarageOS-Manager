from tkinter import *
from tkinter import ttk, messagebox
import sqlite3
from config import get_db

class CategoryClass:
    def __init__(self, root, callback_update=None):
        self.root = root
        self.root.geometry("800x500+250+120") 
        self.root.title("GarageOS Manager - Gestão de Categorias")
        self.callback_update = callback_update
        
        self.bg_color = "#F5F6FA"
        self.primary_color = "#D32F2F"
        self.secondary_color = "#2C3E50"
        
        self.root.config(bg=self.bg_color)
        self.root.resizable(False, False)
        self.root.focus_force()

        self.var_category_id = StringVar()
        self.var_name = StringVar()
        self.search_var = StringVar() 

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background=self.secondary_color, foreground="white")
        style.map("Treeview", background=[('selected', self.primary_color)])
        
        cat_frame = Frame(self.root, bd=2, relief=SOLID, bg="white")
        cat_frame.place(x=10, y=10, width=350, height=480)

        title = Label(cat_frame, text=" Gerenciar Categorias", font=("Segoe UI", 14, "bold"), bg=self.secondary_color, fg="white", anchor="w")
        title.place(x=0, y=0, relwidth=1, height=35)

        Label(cat_frame, text="Nome da Categoria:", font=("Segoe UI", 12, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=60)
        Entry(cat_frame, textvariable=self.var_name, font=("Segoe UI", 12), bg="lightyellow", bd=1, relief=SOLID).place(x=20, y=90, width=310, height=30)

        Button(cat_frame, text="Adicionar", command=self.add, font=("Segoe UI", 12, "bold"), bg="#27AE60", fg="white", cursor="hand2", bd=0).place(x=20, y=140, width=150, height=35)
        Button(cat_frame, text="Excluir", command=self.delete, font=("Segoe UI", 12, "bold"), bg="#E74C3C", fg="white", cursor="hand2", bd=0).place(x=180, y=140, width=150, height=35)
        
        Label(cat_frame, text="Dica: Ao excluir uma categoria,\nos produtos vinculados a ela serão\nmarcados como 'Sem Categoria'.", font=("Segoe UI", 10, "italic"), bg="white", fg="gray", justify=LEFT).place(x=20, y=200)

        search_frame = LabelFrame(self.root, text="Pesquisar Categoria", font=("Segoe UI", 11, "bold"), bd=2, relief=RIDGE, bg=self.bg_color, fg=self.secondary_color)
        search_frame.place(x=380, y=5, width=410, height=70)

        txt_search = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID)
        txt_search.place(x=10, y=10, width=250, height=28)
        txt_search.bind("<KeyRelease>", self.search)

        Button(search_frame, text="Buscar", command=self.search, font=("Segoe UI", 10, "bold"), bg=self.secondary_color, fg="white", cursor="hand2", bd=0).place(x=270, y=10, width=120, height=28)

        cat_frame_tv = Frame(self.root, bd=2, relief=SOLID)
        cat_frame_tv.place(x=380, y=90, width=410, height=400)

        scroll_y = Scrollbar(cat_frame_tv, orient=VERTICAL)
        scroll_x = Scrollbar(cat_frame_tv, orient=HORIZONTAL)
        
        self.category_table = ttk.Treeview(cat_frame_tv, columns=("category_id", "name"), yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.category_table.xview)
        scroll_y.config(command=self.category_table.yview)
        
        self.category_table.heading("category_id", text="ID")
        self.category_table.heading("name", text="NOME DA CATEGORIA")
        self.category_table["show"] = "headings"
        self.category_table.column("category_id", width=50, anchor=CENTER)
        self.category_table.column("name", width=300)
        self.category_table.pack(fill=BOTH, expand=1)
        self.category_table.bind("<ButtonRelease-1>", self.get_data)
        
        self.root.protocol("WM_DELETE_WINDOW", self.close_window)
        self.show()

    def close_window(self):
        if self.callback_update:
            self.callback_update() 
        self.root.destroy()

    def add(self):
        try:
            if self.var_name.get() == "":
                messagebox.showerror("Erro", "Nome da categoria é obrigatório", parent=self.root)
                return

            with get_db() as con:
                cur = con.cursor()
                cur.execute("SELECT * FROM category WHERE name=?", (self.var_name.get(),))
                if cur.fetchone() is not None:
                    messagebox.showerror("Erro", "Esta categoria já existe", parent=self.root)
                    return
                cur.execute("INSERT INTO category (name) VALUES(?)", (self.var_name.get(),))
            
            messagebox.showinfo("Sucesso", "Categoria adicionada com sucesso", parent=self.root)
            self.show()
            self.var_name.set("")

        except Exception as ex:
            messagebox.showerror("Erro", f"Erro devido a: {str(ex)}")

    def show(self):
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row 
                cur = con.cursor()
                cur.execute("SELECT * FROM category")
                rows = cur.fetchall()
                self.category_table.delete(*self.category_table.get_children())
                for row in rows:
                    self.category_table.insert('', END, values=(row['category_id'], row['name']))
        except Exception as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def get_data(self, ev):
        f = self.category_table.focus()
        content = (self.category_table.item(f))
        row = content['values']
        if row:
            self.var_category_id.set(row[0])
            self.var_name.set(row[1])

    def delete(self):
        try:
            if self.var_category_id.get() == "":
                messagebox.showerror("Erro", "Selecione uma categoria na lista", parent=self.root)
                return

            with get_db() as con:
                con.row_factory = sqlite3.Row 
                cur = con.cursor()
                cur.execute("SELECT name FROM category WHERE category_id=?", (self.var_category_id.get(),))
                row = cur.fetchone()
                if row is None:
                    messagebox.showerror("Erro", "Categoria Inválida", parent=self.root)
                    return
                deleted_category_name = row['name']
            
            op = messagebox.askyesno("Confirmar", f"Deseja realmente excluir a categoria '{deleted_category_name}'?", parent=self.root)
            if op:
                with get_db() as con:
                    cur = con.cursor()
                    cur.execute("DELETE FROM category WHERE category_id=?", (self.var_category_id.get(),))
                
                messagebox.showinfo("Excluído", "Categoria excluída com sucesso", parent=self.root)
                self.clear()

        except Exception as ex:
            messagebox.showerror("Erro", f"Erro devido a: {str(ex)}")

    def search(self, ev=None):
        try:
            if self.search_var.get() == "":
                self.show()
                return
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                param = f"%{self.search_var.get()}%"
                cur.execute("SELECT * FROM category WHERE name LIKE ?", (param,))
                rows = cur.fetchall()
                
                self.category_table.delete(*self.category_table.get_children())
                for row in rows:
                    self.category_table.insert('', END, values=(row['category_id'], row['name']))
        except Exception as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def clear(self):
        self.var_category_id.set("")
        self.var_name.set("")
        self.search_var.set("")
        self.show()

if __name__ == "__main__":
    root = Tk()
    obj = CategoryClass(root)
    root.mainloop()