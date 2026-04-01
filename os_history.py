from tkinter import *
from tkinter import ttk, messagebox
import sqlite3
import os
import webbrowser
import urllib.parse
from config import get_db, normalize
from config import get_db, OS_FOLDER

class HistoryOSClass:
    def __init__(self, root, search_term="", os_callback=None):
        self.root = root
        self.os_callback = os_callback
        self.root.geometry("1100x600+150+80") 
        self.root.title("GarageOS-Manager - Histórico de OS")
        
        self.bg_color = "#F5F6FA"
        self.primary_color = "#D32F2F"
        self.secondary_color = "#2C3E50"
        
        self.root.config(bg=self.bg_color)
        self.root.resizable(False, False)
        self.root.focus_force()

        self.os_folder = OS_FOLDER

        self.search_var = StringVar(value=search_term)
        self.status_var = StringVar(value="Todos")
        self.payment_var = StringVar(value="Todos")

        title = Label(self.root, text=" Histórico de Ordens de Serviço", font=("Segoe UI", 16, "bold"), bg=self.secondary_color, fg="white", anchor="w", padx=15)
        title.place(x=0, y=0, relwidth=1, height=50)
        
        search_frame = Frame(self.root, bg=self.bg_color)
        search_frame.place(x=30, y=65, width=1040, height=45)

        Label(search_frame, text="Pesquisar:", font=("Segoe UI", 11, "bold"), bg=self.bg_color, fg=self.secondary_color).pack(side=LEFT, padx=(0, 5))
        
        self.search_timer = None 

        txt_search = Entry(search_frame, textvariable=self.search_var, font=("Segoe UI", 12), bg="white", bd=1, relief=SOLID, width=25)
        txt_search.pack(side=LEFT, padx=5, fill=Y, pady=7)
        txt_search.bind("<KeyRelease>", self.schedule_search)
        
        Label(search_frame, text="Status:", font=("Segoe UI", 11, "bold"), bg=self.bg_color, fg=self.secondary_color).pack(side=LEFT, padx=(15, 5))
        status_options = ["Todos", "Rascunho", "Orçamento", "Aprovado", "Execução", "Finalizada"]
        self.status_combo = ttk.Combobox(search_frame, textvariable=self.status_var, values=status_options, font=("Segoe UI", 11), state="readonly", width=14)
        self.status_combo.pack(side=LEFT, padx=5, pady=8)
        self.status_combo.bind("<<ComboboxSelected>>", self.load_cards)

        Label(search_frame, text="Pagamento:", font=("Segoe UI", 11, "bold"), bg=self.bg_color, fg=self.secondary_color).pack(side=LEFT, padx=(15, 5))
        payment_options = ["Todos", "Pago", "Pendente"]
        self.payment_combo = ttk.Combobox(search_frame, textvariable=self.payment_var, values=payment_options, font=("Segoe UI", 11), state="readonly", width=12)
        self.payment_combo.pack(side=LEFT, padx=5, pady=8)
        self.payment_combo.bind("<<ComboboxSelected>>", self.load_cards)

        Label(self.root, text="💡 Dica: Dê duplo clique num cartão para abrir a OS ou clique com o botão direito para ver o Menu de Opções.", font=("Segoe UI", 10, "italic"), bg=self.bg_color, fg="#7F8C8D").place(x=40, y=115)

        self.card_canvas = Canvas(self.root, bg=self.bg_color, highlightthickness=0)
        self.scroll_y = Scrollbar(self.root, orient="vertical", command=self.card_canvas.yview)
        
        self.card_frame = Frame(self.card_canvas, bg=self.bg_color)
        self.card_canvas.configure(yscrollcommand=self.scroll_y.set)
        self.card_canvas.create_window((0, 0), window=self.card_frame, anchor="nw", width=1030) 

        self.card_canvas.place(x=30, y=145, width=1030, height=390)
        self.scroll_y.place(x=1060, y=145, height=390)

        self.current_page = 1
        self.items_per_page = 50
        self.has_next_page = False

        self.pag_frame = Frame(self.root, bg=self.bg_color)
        self.pag_frame.place(x=30, y=545, width=1030, height=40)

        self.btn_prev = Button(self.pag_frame, text="◄ Anterior", command=self.prev_page, font=("Segoe UI", 11, "bold"), bg="#BDC3C7", fg="black", cursor="hand2", bd=0, state=DISABLED)
        self.btn_prev.pack(side=LEFT, padx=10, pady=5)

        self.lbl_page = Label(self.pag_frame, text="Página 1", font=("Segoe UI", 12, "bold"), bg=self.bg_color, fg=self.secondary_color)
        self.lbl_page.pack(side=LEFT, expand=True)

        self.btn_next = Button(self.pag_frame, text="Próxima ►", command=self.next_page, font=("Segoe UI", 11, "bold"), bg="#3498DB", fg="white", cursor="hand2", bd=0, state=DISABLED)
        self.btn_next.pack(side=RIGHT, padx=10, pady=5)

        self.card_canvas.bind('<Enter>', lambda e: self.card_canvas.bind_all("<MouseWheel>", self.on_mousewheel))
        self.card_canvas.bind('<Leave>', lambda e: self.card_canvas.unbind_all("<MouseWheel>"))

        self.load_cards()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.load_cards(paginating=True)

    def schedule_search(self, event):
        if self.search_timer is not None:
            self.root.after_cancel(self.search_timer)
        self.search_timer = self.root.after(400, lambda: self.load_cards(ev=True))        

    def next_page(self):
        if self.has_next_page:
            self.current_page += 1
            self.load_cards(paginating=True)

    def on_mousewheel(self, event):
        try:
            if self.card_canvas.winfo_exists():
                self.card_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass

    def load_cards(self, ev=None, paginating=False):
        if ev is not None and not paginating:
            self.current_page = 1

        for widget in self.card_frame.winfo_children():
            widget.destroy()

        try:
            with get_db() as con:
                con.row_factory = sqlite3.Row
                cur = con.cursor()
                
                status_filter = self.status_var.get()
                payment_filter = self.payment_var.get()
                
                query = """
                    SELECT o.order_id, c.name, c.contact, c.cpf_cnpj, v.model, v.plate, 
                           o.issue_date, o.net_value, o.operational_status, o.financial_status
                    FROM service_order o
                    LEFT JOIN client c ON o.client_id = c.client_id
                    LEFT JOIN vehicle v ON o.vehicle_id = v.vehicle_id
                    WHERE 1=1
                """
                params = []

                if status_filter != "Todos":
                    query += " AND o.operational_status = ?"
                    params.append(status_filter)
                    
                if payment_filter != "Todos":
                    query += " AND o.financial_status = ?"
                    params.append(payment_filter)

                query += " ORDER BY o.order_id DESC"

                cur.execute(query, tuple(params))
                all_rows = cur.fetchall()

                term = self.search_var.get().strip()
                from config import normalize 
                clean_term = normalize(term) if term else ""

                filtered_rows = []
                for row in all_rows:
                    if clean_term:
                        if term.isdigit() and len(term) <= 6:
                            if str(row['order_id']) == term:
                                filtered_rows.append(row)
                            continue
                        
                        search_text = f"{row['name'] or ''} {row['contact'] or ''} {row['cpf_cnpj'] or ''} {row['model'] or ''} {row['plate'] or ''}"
                        if clean_term in normalize(search_text):
                            filtered_rows.append(row)
                    else:
                        filtered_rows.append(row)

                total_filtered = len(filtered_rows)
                self.has_next_page = total_filtered > (self.current_page * self.items_per_page)
                
                start_idx = (self.current_page - 1) * self.items_per_page
                end_idx = start_idx + self.items_per_page
                page_rows = filtered_rows[start_idx:end_idx]

                created_cards = 0
                for row in page_rows:
                    order_id = row['order_id']
                    name = row['name'] or ""
                    model = row['model'] or ""
                    plate = row['plate'] or ""
                    status = row['operational_status'] or "Rascunho"
                    payment = row['financial_status'] or "Pendente"
                    
                    self.create_card((order_id, name, row['contact'], model, plate, row['issue_date'], row['net_value'], status, payment))
                    created_cards += 1

                if created_cards == 0:
                    Label(self.card_frame, text="Nenhuma Ordem de Serviço encontrada com esses filtros.", font=("Segoe UI", 13, "italic"), bg=self.bg_color, fg="#95A5A6").pack(pady=40)

                self.lbl_page.config(text=f"Página {self.current_page}")
                self.btn_prev.config(state=NORMAL if self.current_page > 1 else DISABLED, bg="#3498DB" if self.current_page > 1 else "#BDC3C7")
                self.btn_next.config(state=NORMAL if self.has_next_page else DISABLED, bg="#3498DB" if self.has_next_page else "#BDC3C7")

                self.card_frame.update_idletasks()  
                self.card_canvas.configure(scrollregion=self.card_canvas.bbox("all"))

        except sqlite3.Error as ex:
            print(f"[ERRO - Histórico OS] Falha ao carregar cartões: {ex}")
            messagebox.showerror("Erro", f"Não foi possível carregar o histórico.\nDetalhe: {ex}", parent=self.root)

    def create_card(self, row_data):
        order_id, client_name, contact, car, plate, issue_date, value, status, payment = row_data
        
        card = Frame(self.card_frame, bd=1, relief=SOLID, bg="white", cursor="hand2")
        card.pack(fill=X, padx=10, pady=8)

        lbl_os = Label(card, text=f"OS Nº: {order_id:06d}", font=("Segoe UI", 14, "bold"), bg="white", fg=self.primary_color, cursor="hand2")
        lbl_os.place(x=20, y=10)
        
        lbl_date = Label(card, text=f"📅 {issue_date}", font=("Segoe UI", 11), bg="white", fg="#7F8C8D", cursor="hand2")
        lbl_date.place(x=20, y=40)
        
        lbl_client = Label(card, text=f"👤 Cliente: {client_name}", font=("Segoe UI", 13, "bold"), bg="white", fg=self.secondary_color, cursor="hand2")
        lbl_client.place(x=220, y=10)
        
        lbl_car = Label(card, text=f"🚗 Veículo: {car}  |  Placa: {plate}", font=("Segoe UI", 11), bg="white", fg=self.secondary_color, cursor="hand2")
        lbl_car.place(x=220, y=40)
        
        status_upper = status.upper()
        if "RASCUNHO" in status_upper:
            status_bg, status_fg = "#6C757D", "white" 
        elif "ORÇAMENTO" in status_upper or "ORCAMENTO" in status_upper:
            status_bg, status_fg = "#FFC107", "black" 
        elif "APROVADO" in status_upper:
            status_bg, status_fg = "#17A2B8", "white" 
        elif "EXECUÇÃO" in status_upper or "EXECUCAO" in status_upper:
            status_bg, status_fg = "#007BFF", "white" 
        elif "FINALIZADO" in status_upper:
            status_bg, status_fg = "#28A745", "white" 
        else:
            status_bg, status_fg = "#333333", "white" 
            
        lbl_status = Label(card, text=f" {status} ", font=("Segoe UI", 10, "bold"), bg=status_bg, fg=status_fg, cursor="hand2")
        lbl_status.place(x=20, y=70)

        payment_bg = "#17A2B8" if payment.upper() == "PAGO" else "#6C757D"
        lbl_payment = Label(card, text=f" {payment} ", font=("Segoe UI", 10, "bold"), bg=payment_bg, fg="white", cursor="hand2")
        
        status_width = lbl_status.winfo_reqwidth()
        lbl_payment.place(x=20 + status_width + 10, y=70)

        lbl_value = Label(card, text=f"R$ {float(value):.2f}", font=("Segoe UI", 18, "bold"), bg="white", fg="#27AE60", cursor="hand2")
        lbl_value.place(x=820, y=30)

        card.configure(height=105)

        order_data = {"order_id": order_id, "client_name": client_name, "contact": contact, "value": value}

        for w in [card, lbl_os, lbl_date, lbl_client, lbl_car, lbl_status, lbl_payment, lbl_value]:
            w.bind("<Double-Button-1>", lambda e, d=order_data: self.edit_os(d["order_id"]))
            w.bind("<Button-3>", lambda e, d=order_data: self.show_menu(e, d))

    def show_menu(self, event, data):
        menu = Menu(self.root, tearoff=0, font=("Segoe UI", 11))
        menu.add_command(label="✏️   Editar Ordem de Serviço", command=lambda: self.edit_os(data["order_id"]))
        menu.add_separator()
        menu.add_command(label="📄   Abrir PDF", command=lambda: self.open_pdf(data["order_id"]))
        menu.add_command(label="🖨️   Imprimir OS", command=lambda: self.print_pdf(data["order_id"]))
        menu.add_separator()
        menu.add_command(label="💬   Enviar via WhatsApp", command=lambda: self.send_whatsapp(data))
        menu.tk_popup(event.x_root, event.y_root)

    def edit_os(self, order_id):
        try: self.card_canvas.unbind_all("<MouseWheel>")
        except: pass

        if self.os_callback:
            self.root.destroy()
            self.os_callback(order_id)
        else:
            from service_order import ServiceOrderClass
            main_win = self.root.master
            self.root.destroy()
            new_win = Toplevel(main_win)
            new_obj = ServiceOrderClass(new_win, load_order_id=order_id)

    def get_pdf_path(self, order_id):
        file_name = f"OS_{order_id:06d}.pdf"
        return os.path.join(self.os_folder, file_name)

    def open_pdf(self, order_id):
        file_path = self.get_pdf_path(order_id)
        if os.path.exists(file_path):
            try: 
                os.startfile(file_path)
            except Exception as e: 
                messagebox.showerror("Erro", f"Não foi possível abrir o arquivo: {e}", parent=self.root)
        else:
            messagebox.showwarning("Arquivo Ausente", f"O PDF da OS Nº {order_id:06d} não foi encontrado na pasta.\n\nO registro financeiro está salvo, mas o arquivo físico pode ter sido deletado ou movido do Desktop.", parent=self.root)

    def print_pdf(self, order_id):
        file_path = self.get_pdf_path(order_id)
        if os.path.exists(file_path):
            try:
                os.startfile(file_path, "print")
                messagebox.showinfo("Imprimir", "Enviando para a impressora padrão...", parent=self.root)
            except Exception as e: 
                messagebox.showerror("Erro", f"Não foi possível imprimir: {e}", parent=self.root)
        else:
            messagebox.showwarning("Arquivo Ausente", f"O PDF da OS Nº {order_id:06d} não foi encontrado para impressão.\nSe precisar, edite a OS e salve novamente para gerar um novo PDF.", parent=self.root)

    def send_whatsapp(self, data):
        phone = str(data["contact"])
        clean_phone = "".join(filter(str.isdigit, phone))
        if not clean_phone or len(clean_phone) < 10:
            messagebox.showerror("Erro", "Celular inválido cadastrado.", parent=self.root)
            return
        if len(clean_phone) == 10 or len(clean_phone) == 11:
            clean_phone = "55" + clean_phone

        first_name = data["client_name"].split(" ")[0]
        formatted_value = f"R$ {float(data['value']):.2f}"
        message = f"Olá {first_name}! Tudo bem? A sua Ordem de Serviço (Nº {data['order_id']:06d}) gerada pelo nosso sistema foi concluída e o valor ficou em {formatted_value}.\n\nQualquer dúvida, estamos à disposição!"
        url = f"https://web.whatsapp.com/send?phone={clean_phone}&text={urllib.parse.quote(message)}"
        
        try: webbrowser.open(url)
        except: messagebox.showerror("Erro", "Erro ao abrir o navegador.", parent=self.root)

if __name__ == "__main__":
    root = Tk()
    obj = HistoryOSClass(root)
    root.mainloop()