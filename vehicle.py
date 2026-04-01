from tkinter import *
from tkinter import ttk, messagebox
import sqlite3

from config import get_db, normalize

class VehicleClass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1000x550+180+100") 
        self.root.title("GarageOS Manager - Gestão de Veículos")
        
        self.bg_color = "#F5F6FA"
        self.primary_color = "#D32F2F"
        self.secondary_color = "#2C3E50"
        
        self.root.config(bg=self.bg_color)
        self.root.resizable(False, False)
        self.root.focus_force()

        self.client_list = []
        self.var_vehicle_id = StringVar()
        self.var_client_id = StringVar()
        self.var_client = StringVar()
        self.var_model = StringVar()
        self.var_plate = StringVar()
        self.search_var = StringVar()

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background=self.secondary_color, foreground="white")
        style.map("Treeview", background=[('selected', self.primary_color)])

        vehicle_frame = Frame(self.root, bd=2, relief=SOLID, bg="white")
        vehicle_frame.place(x=10, y=10, width=420, height=530)

        title = Label(vehicle_frame, text=" Detalhes do Veículo", font=("Segoe UI", 14, "bold"), bg=self.secondary_color, fg="white", anchor="w")
        title.place(x=0, y=0, relwidth=1, height=35)

        Label(vehicle_frame, text="Cliente (Dono):", font=("Segoe UI", 12, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=70)
        
        Entry(vehicle_frame, textvariable=self.var_client, font=("Segoe UI", 12), bg="#ECF0F1", state='readonly', bd=1, relief=SOLID).place(x=20, y=100, width=255, height=28)
        
        btn_search_cli = Button(vehicle_frame, text="🔍 Buscar", command=self.open_client_search, font=("Segoe UI", 10, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0)
        btn_search_cli.place(x=280, y=100, width=80, height=28)
        
        btn_manage_cli = Button(vehicle_frame, text="✎", command=self.open_client_screen, font=("Segoe UI", 13), bg="#ECF0F1", fg=self.secondary_color, activebackground="#BDC3C7", cursor="hand2", bd=1, relief=SOLID)
        btn_manage_cli.place(x=365, y=100, width=35, height=27)

        Label(vehicle_frame, text="Modelo do Carro:", font=("Segoe UI", 12, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=150)
        Entry(vehicle_frame, textvariable=self.var_model, font=("Segoe UI", 12), bg="lightyellow", bd=1, relief=SOLID).place(x=20, y=180, width=380, height=28)

        Label(vehicle_frame, text="Placa:", font=("Segoe UI", 12, "bold"), bg="white", fg=self.secondary_color).place(x=20, y=230)
        Entry(vehicle_frame, textvariable=self.var_plate, font=("Segoe UI", 12), bg="lightyellow", bd=1, relief=SOLID).place(x=20, y=260, width=380, height=28)

        Button(vehicle_frame, text="Salvar", command=self.add, font=("Segoe UI", 12, "bold"), bg="#27AE60", fg="white", cursor="hand2", bd=0).place(x=20, y=360, width=180, height=40)
        Button(vehicle_frame, text="Atualizar", command=self.update, font=("Segoe UI", 12, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0).place(x=220, y=360, width=180, height=40)
        Button(vehicle_frame, text="Excluir", command=self.delete, font=("Segoe UI", 12, "bold"), bg="#E74C3C", fg="white", cursor="hand2", bd=0).place(x=20, y=420, width=180, height=40)
        Button(vehicle_frame, text="Limpar", command=self.clear, font=("Segoe UI", 12, "bold"), bg="#95A5A6", fg="white", cursor="hand2", bd=0).place(x=220, y=420, width=180, height=40)

        search_frame = LabelFrame(self.root, text="Busca Inteligente (Modelo, Placa ou Cliente)", font=("Segoe UI", 11, "bold"), bd=2, relief=RIDGE, bg=self.bg_color, fg=self.secondary_color)
        search_frame.place(x=440, y=5, width=550, height=70)

        txt_search = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID)
        txt_search.place(x=10, y=10, width=390, height=28)
        txt_search.bind("<KeyRelease>", self.search)
        
        Button(search_frame, text="Pesquisar", command=self.search, font=("Segoe UI", 10, "bold"), bg=self.secondary_color, fg="white", cursor="hand2", bd=0).place(x=410, y=10, width=120, height=28)

        table_frame = Frame(self.root, bd=2, relief=SOLID, bg="white")
        table_frame.place(x=440, y=90, width=550, height=450)

        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        scroll_x = Scrollbar(table_frame, orient=HORIZONTAL)
        
        self.vehicle_table = ttk.Treeview(table_frame, columns=("vehicle_id", "client_id", "client_name", "model", "plate"), displaycolumns=("vehicle_id", "client_name", "model", "plate"), yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.vehicle_table.xview)
        scroll_y.config(command=self.vehicle_table.yview)
        
        self.vehicle_table.heading("vehicle_id", text="ID")
        self.vehicle_table.heading("client_name", text="Dono (Cliente)")
        self.vehicle_table.heading("model", text="Modelo")
        self.vehicle_table.heading("plate", text="Placa")
        self.vehicle_table["show"] = "headings"
        
        self.vehicle_table.column("vehicle_id", width=40, anchor=CENTER)
        self.vehicle_table.column("client_name", width=200)
        self.vehicle_table.column("model", width=180)
        self.vehicle_table.column("plate", width=100, anchor=CENTER)
        self.vehicle_table.pack(fill=BOTH, expand=1)
        
        self.vehicle_table.bind("<ButtonRelease-1>", self.get_data)
        self.vehicle_table.bind("<Button-3>", self.show_menu)
        self.show()

    def open_client_search(self):
        from search_modal import ClientSearchModal
        ClientSearchModal(self.root, self.set_client)

    def set_client(self, client_id, name):
        self.var_client_id.set(client_id)    
        self.var_client.set(name)      

    def open_client_screen(self):
        from client import ClientClass
        self.new_win = Toplevel(self.root)
        self.new_obj = ClientClass(self.new_win)
        self.new_win.protocol("WM_DELETE_WINDOW", self.close_and_update)

    def close_and_update(self):
        if hasattr(self, 'new_win') and self.new_win.winfo_exists():
            self.new_win.destroy()

    def show_menu(self, event):
        f = self.vehicle_table.focus()
        if not f: 
            return
            
        placa = self.vehicle_table.set(f, "plate")
        
        if placa:
            menu = Menu(self.root, tearoff=0, font=("Segoe UI", 11))
            menu.add_command(label=f"Ver Histórico da Placa: {placa}", command=lambda: self.open_history(placa))
            menu.tk_popup(event.x_root, event.y_root)

    def open_history(self, search_term):
        from os_history import HistoryOSClass
        self.new_win = Toplevel(self.root)
        self.new_obj = HistoryOSClass(self.new_win, search_term=search_term)

    def add(self):
        if self.var_client_id.get() == "" or self.var_model.get() == "" or self.var_plate.get() == "":
            return messagebox.showerror("Erro", "Todos os campos são obrigatórios", parent=self.root)
        try:
            with get_db() as con:
                cur = con.cursor()
                client_id = self.var_client_id.get() 
                cur.execute("INSERT INTO vehicle(client_id, model, plate) VALUES(?,?,?)", (client_id, self.var_model.get().upper(), self.var_plate.get().upper()))
            messagebox.showinfo("Sucesso", "Veículo adicionado", parent=self.root)
            self.clear()
            self.show()
        except sqlite3.Error as ex:
            messagebox.showerror("Erro de Banco", f"Erro: {str(ex)}")

    def show(self):
        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("SELECT v.vehicle_id, v.client_id, c.name, v.model, v.plate FROM vehicle v LEFT JOIN client c ON v.client_id = c.client_id")
                rows = cur.fetchall()
                self.vehicle_table.delete(*self.vehicle_table.get_children())
                for row in rows: 
                    clean_values = ["" if x is None else x for x in row]
                    self.vehicle_table.insert('', END, values=clean_values)
        except Exception as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

    def get_data(self, ev):
        f = self.vehicle_table.focus()
        content = (self.vehicle_table.item(f))
        row = content['values']
        if row:
            self.var_vehicle_id.set(row[0])
            self.var_client_id.set(row[1]) 
            self.var_client.set(row[2])    
            self.var_model.set(row[3])
            self.var_plate.set(row[4])

    def update(self):
        if self.var_vehicle_id.get() == "": return messagebox.showerror("Erro", "Selecione um veículo na tabela", parent=self.root)
        try:
            with get_db() as con:
                cur = con.cursor()
                client_id = self.var_client_id.get()
                cur.execute("UPDATE vehicle SET client_id=?, model=?, plate=? WHERE vehicle_id=?", (client_id, self.var_model.get().upper(), self.var_plate.get().upper(), self.var_vehicle_id.get(),))
            messagebox.showinfo("Sucesso", "Veículo atualizado", parent=self.root)
            self.show()
        except sqlite3.Error as ex:
            messagebox.showerror("Erro de Banco", f"Erro: {str(ex)}")

    def delete(self):
        if self.var_vehicle_id.get() == "": return messagebox.showerror("Erro", "Selecione um veículo na tabela", parent=self.root)
        op = messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir este veículo?", parent=self.root)
        if op:
            try:
                with get_db() as con:
                    cur = con.cursor()
                    cur.execute("DELETE FROM vehicle WHERE vehicle_id=?", (self.var_vehicle_id.get(),))
                messagebox.showinfo("Excluído", "Veículo excluído com sucesso", parent=self.root)
                self.clear()
            except sqlite3.IntegrityError:
                messagebox.showerror("Erro", "Este veículo possui Ordens de Serviço vinculadas e não pode ser excluído.", parent=self.root)
            except sqlite3.Error as ex:
                messagebox.showerror("Erro de Banco", f"Erro: {str(ex)}")

    def clear(self):
        self.var_vehicle_id.set("")
        self.var_client_id.set("") 
        self.var_client.set("")    
        self.var_model.set("")
        self.var_plate.set("")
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
                cur.execute("SELECT v.vehicle_id, v.client_id, c.name, v.model, v.plate FROM vehicle v LEFT JOIN client c ON v.client_id = c.client_id")
                rows = cur.fetchall()
                self.vehicle_table.delete(*self.vehicle_table.get_children())
                for row in rows:
                    search_text = f"{row['name']} {row['model']} {row['plate']}"
                    if clean_term in normalize(search_text):
                        clean_values = ["" if x is None else x for x in row]
                        self.vehicle_table.insert('', END, values=clean_values)
        except Exception as ex:
            messagebox.showerror("Erro no Banco de Dados", f"Falha ao processar os dados:\n{str(ex)}", parent=self.root)

if __name__ == "__main__":
    root = Tk()
    obj = VehicleClass(root)
    root.mainloop()