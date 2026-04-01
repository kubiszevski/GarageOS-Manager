import os
import csv
import sqlite3
import shutil
from datetime import datetime
from tkinter import messagebox, filedialog

from config import DB_PATH, get_db, BACKUP_FOLDER

class BackupRestore:
    
    @staticmethod
    def get_master_backup_dir():
        master_dir = BACKUP_FOLDER 
        os.makedirs(master_dir, exist_ok=True)
        return master_dir

    @staticmethod
    def export_backup(root):
        try:
            master_dir = BackupRestore.get_master_backup_dir()
            current_date = datetime.now().strftime("%Y-%m-%d_%Hh%Mm%Ss")
            backup_dir = os.path.join(master_dir, f'Backup_{current_date}')
            os.makedirs(backup_dir, exist_ok=True)

            db_path = DB_PATH  
            if os.path.exists(db_path):
                backup_db_path = os.path.join(backup_dir, 'ims_backup_completo.db')
                with sqlite3.connect(db_path) as con:
                    with sqlite3.connect(backup_db_path) as backup_con:
                        con.backup(backup_con)

            with get_db() as con:
                cur = con.cursor()

                tables = {
                    "client": "SELECT * FROM client",
                    "vehicle": "SELECT * FROM vehicle",
                    "product": "SELECT * FROM product",
                    "service_order": "SELECT * FROM service_order",
                    "order_item": "SELECT * FROM order_item",
                    "category": "SELECT * FROM category",
                    "supplier": "SELECT * FROM supplier"
                }

                for file_name, query in tables.items():
                    cur.execute(query)
                    columns = [desc[0].lower() for desc in cur.description]
                    rows = cur.fetchall()

                    csv_path = os.path.join(backup_dir, f'{file_name}.csv')
                    
                    with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
                        writer = csv.writer(f, delimiter=';', quoting=csv.QUOTE_ALL)
                        writer.writerow(columns)
                        
                        treated_rows = []
                        for row in rows:
                            new_row = [str(item).replace('\n', ' ') if item is not None else "" for item in row]
                            treated_rows.append(new_row)
                            
                        writer.writerows(treated_rows)
            
            log_path = os.path.join(master_dir, "historico_backups.log")
            with open(log_path, "a", encoding="utf-8") as log_file:
                log_file.write(f"[{datetime.now()}] EXPORTAÇÃO REALIZADA. Pasta: Backup_{current_date}\n")

            messagebox.showinfo("Backup Concluído", f"Backup de Nível Empresarial realizado com sucesso!\n\nFoi gerada uma cópia física do banco e arquivos CSV na pasta:\nBackups_Auto_Eletrica > Backup_{current_date}", parent=root)
        except Exception as ex:
            messagebox.showerror("Erro de Backup", f"Falha na exportação: {str(ex)}", parent=root)

    @staticmethod
    def convert_value(column, value):
        clean_val = str(value).strip()
        if clean_val.startswith('"') and clean_val.endswith('"'):
            clean_val = clean_val[1:-1].strip()

        if clean_val == "" or clean_val.upper() == "N/A":
            return None 

        if column in ["price", "total_value", "discount", "tax", "other_fees", "net_value", "unit_price", "subtotal"]:
            try: return float(clean_val.replace(',', '.'))
            except ValueError: return 0.0
            
        # Adicionado o min_stock na conversão de números inteiros
        if column in ["quantity", "min_stock", "client_id", "vehicle_id", "product_id", "supplier_id", "order_id", "item_id", "category_id"]:
            try: return int(float(clean_val))
            except ValueError: return None

        return clean_val

    @staticmethod
    def import_backup(root, callback_update=None):
        filepath = filedialog.askopenfilename(title="Selecione o arquivo CSV ou DB para Importar/Restaurar", filetypes=(("CSV Files", "*.csv"), ("Database Files", "*.db"), ("All Files", "*.*")))
        if not filepath: return

        if filepath.endswith('.db'):
            op = messagebox.askyesno("Atenção Crítica - Restauração Total", "Você selecionou um arquivo de banco de dados (.db).\n\nIsso irá SUBSTITUIR COMPLETAMENTE o banco atual do sistema.\nTodos os dados inseridos após esse backup serão perdidos.\n\nTem certeza absoluta que deseja restaurar este backup?", parent=root)
            if op:
                try:
                    shutil.copy2(filepath, DB_PATH)
                    messagebox.showinfo("Sucesso Crítico", "Banco de dados restaurado com sucesso!\n\nO sistema será fechado agora para aplicar as alterações com segurança. Por favor, abra-o novamente.", parent=root)
                    root.quit() 
                except Exception as ex:
                    messagebox.showerror("Erro Crítico", f"Falha ao restaurar banco físico: {str(ex)}", parent=root)
            return 
            
        try:
            try:
                f = open(filepath, 'r', encoding='utf-8-sig', newline='')
            except UnicodeDecodeError:
                f = open(filepath, 'r', encoding='latin-1', newline='')

            with f:
                sample = f.read(2048)
                f.seek(0)
                
                if not sample.strip():
                    return messagebox.showinfo("Aviso", "O arquivo está vazio.", parent=root)

                separator = ';' if sample.count(';') >= sample.count(',') else ','
                reader = csv.reader(f, delimiter=separator)
                
                try:
                    header_row = next(reader)
                except StopIteration:
                    return messagebox.showinfo("Aviso", "O arquivo não possui cabeçalho.", parent=root)
                
                clean_header = [col.strip().lower() for col in header_row if col.strip()]

                # Adicionado min_stock na régua do produto
                expected_cols = {
                    "client": ["client_id", "name", "contact", "cpf_cnpj", "address"],
                    "vehicle": ["vehicle_id", "client_id", "model", "plate"],
                    "product": ["product_id", "category_id", "supplier_id", "name", "price", "quantity", "min_stock", "status", "type", "unit"],
                    "supplier": ["supplier_id", "name", "contact", "description"],
                    "service_order": ["order_id", "client_id", "vehicle_id", "issue_date", "service_description", "notes", "internal_notes", "total_value", "discount", "tax", "other_fees", "net_value", "operational_status", "financial_status"],
                    "order_item": ["item_id", "order_id", "product_id", "quantity", "unit_price", "subtotal"],
                    "category": ["category_id", "name"]
                }

                target_table = ""
                for table, columns in expected_cols.items():
                    if clean_header == columns:
                        target_table = table
                        break

                if not target_table:
                    messagebox.showerror("Erro de Estrutura", "O arquivo CSV possui colunas alteradas, ausentes ou numa ordem incorreta.\n\nPara garantir a segurança do banco, a primeira linha (cabeçalho) deve corresponder EXATAMENTE ao formato exportado pelo sistema.", parent=root)
                    return

                if target_table == "client":
                    query_upsert = """INSERT INTO client (client_id, name, contact, cpf_cnpj, address) VALUES (?,?,?,?,?) 
                                      ON CONFLICT(client_id) DO UPDATE SET name=excluded.name, contact=excluded.contact, cpf_cnpj=excluded.cpf_cnpj, address=excluded.address"""
                elif target_table == "vehicle":
                    query_upsert = """INSERT INTO vehicle (vehicle_id, client_id, model, plate) VALUES (?,?,?,?)
                                      ON CONFLICT(vehicle_id) DO UPDATE SET client_id=excluded.client_id, model=excluded.model, plate=excluded.plate"""
                elif target_table == "product":
                    # Atualizada a query de produto para suportar o min_stock
                    query_upsert = """INSERT INTO product (product_id, category_id, supplier_id, name, price, quantity, min_stock, status, type, unit) VALUES (?,?,?,?,?,?,?,?,?,?)
                                      ON CONFLICT(product_id) DO UPDATE SET category_id=excluded.category_id, supplier_id=excluded.supplier_id, name=excluded.name, price=excluded.price, quantity=excluded.quantity, min_stock=excluded.min_stock, status=excluded.status, type=excluded.type, unit=excluded.unit"""
                elif target_table == "supplier":
                    query_upsert = """INSERT INTO supplier (supplier_id, name, contact, description) VALUES (?,?,?,?)
                                      ON CONFLICT(supplier_id) DO UPDATE SET name=excluded.name, contact=excluded.contact, description=excluded.description"""
                elif target_table == "service_order":
                    query_upsert = """INSERT INTO service_order (order_id, client_id, vehicle_id, issue_date, service_description, notes, internal_notes, total_value, discount, tax, other_fees, net_value, operational_status, financial_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                                      ON CONFLICT(order_id) DO UPDATE SET client_id=excluded.client_id, vehicle_id=excluded.vehicle_id, issue_date=excluded.issue_date, service_description=excluded.service_description, notes=excluded.notes, internal_notes=excluded.internal_notes, total_value=excluded.total_value, discount=excluded.discount, tax=excluded.tax, other_fees=excluded.other_fees, net_value=excluded.net_value, operational_status=excluded.operational_status, financial_status=excluded.financial_status"""
                elif target_table == "order_item":
                    query_upsert = """INSERT INTO order_item (item_id, order_id, product_id, quantity, unit_price, subtotal) VALUES (?,?,?,?,?,?)
                                      ON CONFLICT(item_id) DO UPDATE SET order_id=excluded.order_id, product_id=excluded.product_id, quantity=excluded.quantity, unit_price=excluded.unit_price, subtotal=excluded.subtotal"""
                elif target_table == "category":
                    query_upsert = """INSERT INTO category (category_id, name) VALUES (?,?)
                                      ON CONFLICT(category_id) DO UPDATE SET name=excluded.name"""

                op = messagebox.askyesno("Atenção - Restauro Seguro", f"Tabela identificada: {target_table.upper()}.\n\nOs registros existentes serão atualizados (UPSERT). Novos registros serão adicionados.\nDeseja prosseguir?", parent=root)
                if not op: return

                expected_columns = expected_cols[target_table]
                expected_len = len(expected_columns)
                
                prepared_records = []
                parse_errors = []

                for row_idx, row in enumerate(reader, start=2):
                    if not row or "".join(row).strip() == "": 
                        continue
                    
                    if len(row) != expected_len:
                        parse_errors.append(f"Linha {row_idx}: Quantidade incorreta de colunas. Esperado {expected_len}, encontrado {len(row)}.")
                        continue

                    final_row = []
                    for i, col_esp in enumerate(expected_columns):
                        final_row.append(BackupRestore.convert_value(col_esp, row[i]))
                    
                    prepared_records.append(tuple(final_row))

                # Correção H-06: Bloqueio contra falso sucesso e Rollback absoluto
                success_count = 0
                db_error = None
                try:
                    with get_db() as con: 
                        cur = con.cursor()
                        cur.executemany(query_upsert, prepared_records)
                    success_count = len(prepared_records)
                except sqlite3.Error as e:
                    db_error = str(e)
                    parse_errors.append(f"Erro Crítico de Banco (Rollback executado). Transação abortada: {db_error}")

                master_dir = BackupRestore.get_master_backup_dir()
                log_path = os.path.join(master_dir, "historico_importacoes.log")
                
                with open(log_path, "a", encoding="utf-8") as log_file:
                    log_file.write(f"\n[{datetime.now()}] IMPORTAÇÃO - Tabela: {target_table.upper()} | Arquivo: {os.path.basename(filepath)}\n")
                    log_file.write(f"Sucessos processados: {success_count}\n")
                    if parse_errors:
                        log_file.write(f"Erros encontrados:\n" + "\n".join(parse_errors) + "\n")

                # Sistema de Mensagens baseado no sucesso real
                if success_count > 0 and not parse_errors:
                    messagebox.showinfo("Sucesso", f"{success_count} registros foram importados e validados na tabela {target_table.upper()} com segurança!", parent=root)
                elif success_count > 0 and parse_errors:
                    messagebox.showwarning("Aviso", f"{success_count} registros salvos, mas ocorreram erros em algumas linhas.\n\nVerifique o arquivo 'historico_importacoes.log' na pasta de Backups.", parent=root)
                else:
                    messagebox.showerror("Falha na Importação", f"NENHUM registro foi salvo.\n\nO banco de dados rejeitou a importação para proteger a integridade do sistema.\nMotivo provável: {db_error}\n\nVerifique o log de erros.", parent=root)
                
                # Correção X-04: Dá meio segundo de "respiro" para o banco antes de mandar o Dashboard ler
                if callback_update and success_count > 0:
                    root.after(500, callback_update)

        except Exception as ex:
            messagebox.showerror("Erro de Importação", f"Falha ao processar o arquivo.\nDetalhes: {str(ex)}", parent=root)