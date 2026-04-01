from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import time
import sqlite3
import os
import threading

from client import ClientClass
from vehicle import VehicleClass
from service_order import ServiceOrderClass
from product import ProductClass
from supplier import SupplierClass
from os_history import HistoryOSClass
from backup_restore import BackupRestore

from config import OS_FOLDER, BACKUP_FOLDER, get_db
from create_db import create_db

class IMS:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1150x700+10+10")
        self.root.title("GarageOS Manager - Sistema de Gestão V1")
        self.root.resizable(False, False)
        self.root.config(bg="#F5F6FA") 

        self.primary_color = "#D32F2F" 
        self.secondary_color = "#2C3E50" 

        os.makedirs(OS_FOLDER, exist_ok=True)
        os.makedirs(BACKUP_FOLDER, exist_ok=True)

        header_bg = Label(self.root, bg=self.secondary_color)
        header_bg.place(x=0, y=0, relwidth=1, height=70)

        # Correção H-03: Caminho absoluto para a imagem
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            img_path = os.path.join(base_dir, "images", "logo.png")
            img = Image.open(img_path)
            img = img.resize((200, 200))
            self.icon_title = ImageTk.PhotoImage(img)
            self.logo_label = Label(self.root, image=self.icon_title, bg=self.secondary_color)
            self.logo_label.place(x=30, y=-65) 
        except Exception as e: 
            print(f"Aviso: Logo não carregada. Erro: {e}")
        
        self.search_var = StringVar()
        lbl_search = Label(self.root, text="Pesquisar Nº da OS:", font=("Segoe UI", 12, "bold"), bg=self.secondary_color, fg="white")
        lbl_search.place(x=265, y=20)
        
        txt_search = Entry(self.root, textvariable=self.search_var, font=("Segoe UI", 12), bg="white", width=14)
        txt_search.place(x=425, y=22, height=30)
        txt_search.bind("<Return>", lambda e: self.search_os())
        
        btn_search = Button(self.root, text="Buscar", command=self.search_os, font=("Segoe UI", 10, "bold"), bg="#ECF0F1", cursor="hand2", bd=2)
        btn_search.place(x=560, y=22, height=30, width=60)

        self.btn_backup = Button(self.root, text="Exportar Backup", command=lambda: BackupRestore.export_backup(self.root), font=("Segoe UI", 12, "bold"), bg="#7F8C8D", fg="white", cursor="hand2", bd=3, relief=RAISED)
        self.btn_backup.place(x=635, y=10, height=50, width=160)
        self.btn_backup.bind("<Enter>", lambda e: self.btn_backup.config(bg="#95A5A6"))
        self.btn_backup.bind("<Leave>", lambda e: self.btn_backup.config(bg="#7F8C8D"))

        self.btn_import = Button(self.root, text="Importar Dados", command=lambda: BackupRestore.import_backup(self.root, self.update_data), font=("Segoe UI", 12, "bold"), bg="#95A5A6", fg="white", cursor="hand2", bd=3, relief=RAISED)
        self.btn_import.place(x=805, y=10, height=50, width=160)
        self.btn_import.bind("<Enter>", lambda e: self.btn_import.config(bg="#BDC3C7"))
        self.btn_import.bind("<Leave>", lambda e: self.btn_import.config(bg="#95A5A6"))

        self.btn_logout = Button(self.root, text="Sair do Sistema", command=self.root.quit, font=("Segoe UI", 13, "bold"), bg=self.primary_color, fg="white", cursor="hand2", bd=3, relief=RAISED)
        self.btn_logout.place(x=975, y=10, height=50, width=150)
        self.btn_logout.bind("<Enter>", lambda e: self.btn_logout.config(bg="#F44336"))
        self.btn_logout.bind("<Leave>", lambda e: self.btn_logout.config(bg=self.primary_color))

        self.lbl_clock = Label(self.root, text="Carregando o sistema...", font=("Segoe UI", 14), bg="#34495E", fg="white")
        self.lbl_clock.place(x=0, y=70, relwidth=1, height=30)

        left_menu = Frame(self.root, bd=0, relief=FLAT, bg=self.secondary_color)
        left_menu.place(x=0, y=100, width=260, height=600)

        lbl_menu = Label(left_menu, text="MENU", font=("Segoe UI", 15, "bold"), bg=self.primary_color, fg="white", pady=10, bd=3, relief=RIDGE)
        lbl_menu.pack(side=TOP, fill=X, pady=(0, 15))

        self.create_menu_button(left_menu, "👥", "Clientes", self.open_client)
        self.create_menu_button(left_menu, "🚗", "Veículos", self.open_vehicle)
        self.create_menu_button(left_menu, "🏢", "Fornecedores", self.open_supplier)
        self.create_menu_button(left_menu, "📦", "Estoque", self.open_product)
        self.create_menu_button(left_menu, "⚙️", "Ordem de Serviço", self.open_service_order)
        self.create_menu_button(left_menu, "📋", "Histórico de OS", self.open_history)
        
        Frame(left_menu, bg="#34495E", height=2).pack(fill=X, pady=10, padx=10) 
        
        self.create_menu_button(left_menu, "📁", "Abrir Pasta de OS", self.open_os_folder)
        self.create_menu_button(left_menu, "📁", "Abrir Pasta Backups", self.open_backups_folder)
        
        self.lbl_val_clients = self.create_card(300, 130, "Total Clientes")
        self.lbl_val_products = self.create_card(720, 130, "Peças no Estoque")
        
        self.lbl_stock_alert = Label(self.root, text="", bg=self.primary_color, fg="yellow", font=("Segoe UI", 11, "bold"))
        self.lbl_stock_alert.place(x=725, y=220, width=340, height=25)

        self.lbl_val_orders = self.create_card(300, 270, "OS Emitidas (PDFs)")
        self.lbl_val_pending = self.create_card(720, 270, "OS Pendentes")

        self.create_latest_os_table()

        # Correção L-05: Pack para Place no Footer
        lbl_footer = Label(self.root, text="GarageOS Manager - Sistema de Gestão de Oficina V1", font=("Segoe UI", 11), bg="#34495E", fg="white")
        lbl_footer.place(x=0, rely=0.96, relwidth=1, height=30)

        self.update_clock()
        self.update_data()
        self.load_latest_os()

    def create_card(self, x, y, title_text):
        frame = Frame(self.root, bd=3, relief=RIDGE, bg=self.primary_color)
        frame.place(x=x, y=y, height=120, width=350)
        
        lbl_title = Label(frame, text=title_text, font=("Segoe UI", 14, "bold"), bg=self.primary_color, fg="white", anchor=CENTER)
        lbl_title.place(x=0, y=10, relwidth=1)
        
        lbl_value = Label(frame, text="0", font=("Segoe UI", 25, "bold"), bg=self.primary_color, fg="white", anchor=CENTER)
        lbl_value.place(x=0, y=35, relwidth=1)
        return lbl_value

    def create_latest_os_table(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))

        table_frame = Frame(self.root, bd=3, relief=RIDGE, bg="white")
        table_frame.place(x=300, y=420, width=770, height=230)

        header_frame = Frame(table_frame, bg=self.secondary_color)
        header_frame.pack(side=TOP, fill=X)

        lbl_table = Label(header_frame, text="Últimas 10 Ordens de Serviço (Duplo Clique para Abrir)", font=("Segoe UI", 12, "bold"), bg=self.secondary_color, fg="white")
        lbl_table.pack(side=LEFT, padx=10, pady=5)

        btn_refresh = Button(header_frame, text="🔄 Atualizar", command=self.update_data, font=("Segoe UI", 10, "bold"), bg="#34495E", fg="white", cursor="hand2", bd=0, padx=10)
        btn_refresh.pack(side=RIGHT, padx=10, pady=5)
        btn_refresh.bind("<Enter>", lambda e: btn_refresh.config(bg="#7F8C8D"))
        btn_refresh.bind("<Leave>", lambda e: btn_refresh.config(bg="#34495E"))

        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        self.os_table = ttk.Treeview(table_frame, columns=("ID", "Cliente", "Placa", "Data", "Status"), show="headings", yscrollcommand=scroll_y.set)
        
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_y.config(command=self.os_table.yview)

        self.os_table.heading("ID", text="Nº OS")
        self.os_table.heading("Cliente", text="Cliente")
        self.os_table.heading("Placa", text="Placa")
        self.os_table.heading("Data", text="Data")
        self.os_table.heading("Status", text="Status (Operacional)")

        self.os_table.column("ID", width=60, anchor=CENTER)
        self.os_table.column("Cliente", width=250, anchor=W)
        self.os_table.column("Placa", width=120, anchor=CENTER)
        self.os_table.column("Data", width=120, anchor=CENTER)
        self.os_table.column("Status", width=150, anchor=CENTER)
        
        self.os_table.pack(fill=BOTH, expand=1)
        self.os_table.bind("<Double-1>", self.open_selected_os)

    def create_menu_button(self, parent, icon, text, command):
        formatted_text = f"{icon}   {text}"
        btn = Button(parent, text=formatted_text, command=command, font=("Segoe UI", 13, "bold"), bg="#ECF0F1", fg=self.secondary_color, bd=0, cursor="hand2", anchor="w", padx=20, pady=5)
        btn.pack(side=TOP, fill=X, pady=2, padx=10)
        btn.bind("<Enter>", lambda e: btn.config(bg="#FFFFFF")) 
        btn.bind("<Leave>", lambda e: btn.config(bg="#ECF0F1")) 

    # Correção M-03 e C-03: Busca simplificada e 100% focada no ID da OS
    def search_os(self):
        term = self.search_var.get().strip()
        if not term:
            return messagebox.showwarning("Aviso", "Digite o número da OS para pesquisar.", parent=self.root)
        
        if not term.isdigit():
            return messagebox.showerror("Formato Inválido", "Por favor, digite apenas números na busca.", parent=self.root)

        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                cur.execute("SELECT order_id FROM service_order WHERE order_id = ?", (term,))
                result = cur.fetchone()

            if result:
                found_id = result['order_id']
                self.new_win = Toplevel(self.root)
                # Correção C-03: Passando o parâmetro load_order_id correto
                self.new_obj = ServiceOrderClass(self.new_win, load_order_id=found_id)
            else:
                messagebox.showerror("Não Encontrado", f"Nenhuma OS encontrada com o número {term}.", parent=self.root)
                
        except sqlite3.Error as e:
            messagebox.showerror("Erro de Banco", f"Erro ao buscar: {str(e)}", parent=self.root)

    def open_selected_os(self, event):
        item = self.os_table.focus()
        if not item: return
        values = self.os_table.item(item, "values")
        if values:
            os_id = values[0]
            self.new_win = Toplevel(self.root)
            # Correção C-03: Passando o parâmetro load_order_id correto
            self.new_obj = ServiceOrderClass(self.new_win, load_order_id=os_id)

    def close_old_window(self):
        if hasattr(self, 'new_win') and self.new_win.winfo_exists():
            self.new_win.destroy()

    def open_client(self): self.close_old_window(); self.new_win = Toplevel(self.root); self.new_obj = ClientClass(self.new_win)
    def open_vehicle(self): self.close_old_window(); self.new_win = Toplevel(self.root); self.new_obj = VehicleClass(self.new_win)
    def open_service_order(self): self.close_old_window(); self.new_win = Toplevel(self.root); self.new_obj = ServiceOrderClass(self.new_win)
    def open_history(self): self.close_old_window(); self.new_win = Toplevel(self.root); self.new_obj = HistoryOSClass(self.new_win)
    def open_product(self): self.close_old_window(); self.new_win = Toplevel(self.root); self.new_obj = ProductClass(self.new_win)
    def open_supplier(self): self.close_old_window(); self.new_win = Toplevel(self.root); self.new_obj = SupplierClass(self.new_win)

    def open_os_folder(self):
        try: 
            os.makedirs(OS_FOLDER, exist_ok=True)
            os.startfile(OS_FOLDER) 
        except Exception as e: 
            messagebox.showerror("Erro", f"Erro ao abrir pasta: {e}", parent=self.root)

    def open_backups_folder(self):
        try: 
            os.makedirs(BACKUP_FOLDER, exist_ok=True)
            os.startfile(BACKUP_FOLDER)
        except Exception as e: 
            messagebox.showerror("Erro", f"Erro ao abrir pasta: {e}", parent=self.root)

    def load_latest_os(self):
        try:
            with get_db() as con:
                cur = con.cursor()
                cur.execute("""
                    SELECT os.order_id, c.name, v.plate, os.issue_date, os.operational_status 
                    FROM service_order os
                    LEFT JOIN client c ON os.client_id = c.client_id
                    LEFT JOIN vehicle v ON os.vehicle_id = v.vehicle_id
                    ORDER BY os.order_id DESC LIMIT 10
                """)
                rows = cur.fetchall()
                self.os_table.delete(*self.os_table.get_children()) 
                for row in rows:
                    self.os_table.insert('', END, values=tuple(row)) 
        except sqlite3.Error as e:
            print(f"[ERROR - Dashboard] Failed to update latest OS: {e}")

    def update_clock(self):
        current_hour = int(time.strftime("%H"))
        if current_hour < 12: greeting = "Bom dia"
        elif current_hour < 18: greeting = "Boa tarde"
        else: greeting = "Boa noite"

        current_time = time.strftime("%H:%M:%S")
        current_date = time.strftime("%d/%m/%Y")
        
        self.lbl_clock.config(text=f"{greeting} | Data: {str(current_date)} | Hora: {str(current_time)}")
        self.lbl_clock.after(1000, self.update_clock) 
    
    def update_data(self):
        if getattr(self, '_is_updating', False):
            return
        
        self._is_updating = True
        threading.Thread(target=self._fetch_data_worker, daemon=True).start()

    def _fetch_data_worker(self):
        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                # Fase 3: Consulta inteligente usando o min_stock do próprio produto!
                cur.execute("""
                    SELECT
                        (SELECT COUNT(*) FROM client) as total_clients,
                        (SELECT COUNT(*) FROM product WHERE type != 'Serviço' AND status != 'Excluído') as total_parts,
                        (SELECT COUNT(*) FROM product WHERE type != 'Serviço' AND quantity <= min_stock AND status != 'Excluído') as low_stock,
                        (SELECT COUNT(*) FROM service_order WHERE financial_status = 'Pendente') as pending_os
                """)
                row = cur.fetchone()
                
            pdf_count = len([f for f in os.listdir(OS_FOLDER) if f.endswith('.pdf')]) if os.path.exists(OS_FOLDER) else 0

            results = {
                'clients': row['total_clients'],
                'parts': row['total_parts'],
                'low_stock': row['low_stock'],
                'pending': row['pending_os'],
                'pdfs': pdf_count
            }

            self.root.after(0, self._apply_data_to_ui, results)

        except sqlite3.OperationalError as e:
            print(f"[Aviso] Dashboard aguardando liberação do banco: {e}")
            self.root.after(0, self._schedule_next_update)
            
        except Exception as e:
            print(f"[Erro - Dashboard] Falha na atualização: {e}")
            self.root.after(0, self._schedule_next_update)

    def _apply_data_to_ui(self, data):
        self.lbl_val_clients.config(text=str(data['clients']))
        self.lbl_val_products.config(text=str(data['parts']))
        
        if data['low_stock'] > 0:
            self.lbl_stock_alert.config(text=f"⚠️ {data['low_stock']} peça(s) no estoque mínimo!")
        else:
            self.lbl_stock_alert.config(text="")

        self.lbl_val_orders.config(text=str(data['pdfs']))
        self.lbl_val_pending.config(text=str(data['pending']))
        
        self.load_latest_os()
        self._schedule_next_update()

    def _schedule_next_update(self):
        self._is_updating = False
        self.root.after(20000, self.update_data)

if __name__ == "__main__":
    create_db() 
    root = Tk()
    obj = IMS(root)
    root.mainloop()