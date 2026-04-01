from tkinter import *
from tkinter import ttk
import sqlite3
from config import get_db, normalize

class ClientSearchModal:
    def __init__(self, parent, callback):
        self.top = Toplevel(parent)
        self.top.geometry("600x400+350+150")
        self.top.title("Buscar Cliente")
        self.top.config(bg="#F5F6FA")
        self.top.resizable(False, False)
        self.callback = callback

        self.search_var = StringVar()

        Label(self.top, text="Digite o nome, CPF ou contato:", bg="#F5F6FA", font=("Segoe UI", 11, "bold"), fg="#2C3E50").pack(pady=(10,0))
        
        search_frame = Frame(self.top, bg="#F5F6FA")
        search_frame.pack(pady=5, fill=X, padx=20)
        
        txt_search = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 12), bd=1, relief=SOLID)
        txt_search.pack(side=LEFT, fill=X, expand=True, padx=(0, 10))
        txt_search.bind("<KeyRelease>", self.search)
        txt_search.focus()

        btn_search = Button(search_frame, text="Buscar", command=self.search, font=("Segoe UI", 10, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0)
        btn_search.pack(side=RIGHT, ipadx=10)

        table_frame = Frame(self.top, bd=2, relief=SOLID)
        table_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)

        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        self.client_table = ttk.Treeview(table_frame, columns=("client_id", "name", "contact", "cpf_cnpj"), show="headings", yscrollcommand=scroll_y.set)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_y.config(command=self.client_table.yview)

        self.client_table.heading("client_id", text="ID")
        self.client_table.heading("name", text="Nome")
        self.client_table.heading("contact", text="Contato")
        self.client_table.heading("cpf_cnpj", text="CPF/CNPJ")

        self.client_table.column("client_id", width=40, anchor=CENTER)
        self.client_table.column("name", width=200)
        self.client_table.column("contact", width=120)
        self.client_table.column("cpf_cnpj", width=150)

        self.client_table.pack(fill=BOTH, expand=True)
        self.client_table.bind("<Double-1>", self.select_client)
        self.client_table.bind("<Return>", self.select_client)

        Label(self.top, text="Dê um duplo-clique no cliente para selecionar", bg="#F5F6FA", font=("Segoe UI", 10, "italic"), fg="gray").pack(pady=(0, 10))

        self.search()

        self.top.grab_set()
        self.top.wait_window()

    def search(self, event=None):
        term = self.search_var.get().strip()
        clean_term = normalize(term)
        
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("SELECT client_id, name, contact, cpf_cnpj FROM client")
                rows = cur.fetchall()
                
                self.client_table.delete(*self.client_table.get_children())
                for row in rows:
                    search_text = f"{row['name']} {row['contact']} {row['cpf_cnpj']}"
                    if not term or clean_term in normalize(search_text):
                        self.client_table.insert('', END, values=(row['client_id'], row['name'], row['contact'], row['cpf_cnpj']))
        except Exception as e:
            print(f"Erro na busca do modal: {e}")

    def select_client(self, event=None):
        focused = self.client_table.focus()
        if not focused: return
        
        values = self.client_table.item(focused, 'values')
        if values:
            client_id = values[0]
            client_name = values[1]
            self.callback(client_id, client_name)
            self.top.destroy()