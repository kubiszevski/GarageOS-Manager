import sqlite3
from config import DB_PATH

def populate_dummy_data(con, cur):
    cur.execute("SELECT COUNT(*) FROM client")
    if cur.fetchone()[0] > 0:
        return

    print("Semeando banco de dados com 10 exemplos por categoria...")

    suppliers = [
        ("Bosch Autoparts", "11999999999", "Distribuidora oficial Bosch"),
        ("Moura Baterias S/A", "11888888888", "Fornecedor direto de baterias"),
        ("Distribuidora Sul Peças", "51977777777", "Atacado geral de peças elétricas")
    ]
    cur.executemany("INSERT INTO supplier (name, contact, description) VALUES (?,?,?)", suppliers)

    clients = [
        ("João da Silva", "55999991111", "00100200304", "Rua das Flores, 123 - Centro"),
        ("Maria Oliveira", "55988882222", "00200300405", "Av. Brasil, 456 - Bairro Alto"),
        ("Carlos Souza", "55977773333", "00300400506", "Rua do Comércio, 789 - Centro"),
        ("Ana Costa", "55966664444", "00400500607", "Rua Sete de Setembro, 101 - Fátima"),
        ("Empresa Logística RS", "55955555555", "12345678000199", "Rodovia BR 386, Km 30"),
        ("Ricardo Santos", "55944446666", "00500600708", "Rua Independência, 500"),
        ("Fernanda Lima", "55933337777", "00600700809", "Av. Maurício Cardoso, 210"),
        ("Paulo Roberto", "55922228888", "00700800910", "Rua do Bosque, 45"),
        ("Juliana Mendes", "55911119999", "00800901011", "Rua XV de Novembro, 880"),
        ("Auto Escola Confiança", "55900000000", "98765432000188", "Rua Principal, 10")
    ]
    cur.executemany("INSERT INTO client (name, contact, cpf_cnpj, address) VALUES (?,?,?,?)", clients)

    vehicles = [
        (1, "VW Gol 1.6", "ABC1234"),
        (2, "Chevrolet Onix", "DEF5678"),
        (3, "Honda Civic", "GHI9012"),
        (4, "Toyota Corolla", "JKL3456"),
        (5, "Scania R440", "MNO7890"),
        (6, "Fiat Uno Mille", "PQR1234"),
        (7, "Ford Ka 1.0", "STU5678"),
        (8, "VW Saveiro Cross", "VWX9012"),
        (9, "Hyundai HB20", "YZA3456"),
        (10, "Toyota Hilux", "BCD7890")
    ]
    cur.executemany("INSERT INTO vehicle (client_id, model, plate) VALUES (?,?,?)", vehicles)

    products = [
        (2, None, "MÃO DE OBRA", 150.0, 9999, 0, 'Ativo', 'Serviço', 'SV'),
        (1, 2, "BATERIA MOURA 60AH", 480.0, 12, 5, 'Ativo', 'Peça', 'UN'),
        (1, 1, "LÂMPADA H4 55W", 25.0, 45, 10, 'Ativo', 'Peça', 'UN'),
        (1, 3, "RELÉ AUXILIAR DNI 0102", 35.0, 20, 5, 'Ativo', 'Peça', 'UN'),
        (1, 3, "FUSÍVEL MÉDIO 15A", 1.50, 200, 50, 'Ativo', 'Peça', 'UN'),
        (1, 3, "CABO FLEXÍVEL 6MM", 8.50, 100, 20, 'Ativo', 'Peça', 'MT'),
        (2, None, "CARGA DE GÁS R134A", 220.0, 9999, 0, 'Ativo', 'Serviço', 'SV'),
        (1, 1, "MOTOR DE PARTIDA BOSCH", 850.0, 3, 2, 'Ativo', 'Peça', 'UN'),
        (1, 3, "TERMINAL DE BATERIA", 18.0, 30, 10, 'Ativo', 'Peça', 'UN'),
        (1, 1, "ALTERNADOR 90A REVISADO", 650.0, 2, 1, 'Ativo', 'Peça', 'UN')
    ]
    cur.executemany("INSERT INTO product (category_id, supplier_id, name, price, quantity, min_stock, status, type, unit) VALUES (?,?,?,?,?,?,?,?,?)", products)

    orders = [
        (1, 1, 1, "10/03/2026", "Troca de lâmpadas.", "", "", 175.0, 0.0, 0.0, 0.0, 175.0, "Finalizada", "Pago"),
        (2, 2, 2, "12/03/2026", "Instalação rádio.", "", "", 150.0, 0.0, 0.0, 0.0, 150.0, "Finalizada", "Pago"),
        (3, 3, 3, "15/03/2026", "Troca de bateria.", "", "", 515.0, 15.0, 0.0, 0.0, 500.0, "Finalizada", "Pago"),
        (4, 4, 4, "20/03/2026", "Revisão ar condic.", "", "", 370.0, 0.0, 0.0, 0.0, 370.0, "Aprovado", "Pendente"),
        (5, 5, 5, "25/03/2026", "Manutenção Scania.", "", "", 1200.0, 50.0, 0.0, 0.0, 1150.0, "Execução", "Pendente"),
        (6, 6, 6, "28/03/2026", "Curto circuito painel.", "", "", 300.0, 0.0, 0.0, 0.0, 300.0, "Aprovado", "Pendente"),
        (7, 7, 7, "30/03/2026", "Luz de injeção acesa.", "", "", 150.0, 0.0, 0.0, 0.0, 150.0, "Orçamento", "Pendente"),
        (8, 8, 8, "01/04/2026", "Instalação de LEDs.", "", "", 450.0, 20.0, 0.0, 0.0, 430.0, "Orçamento", "Pendente"),
        (9, 9, 9, "01/04/2026", "Troca de alternador.", "", "", 800.0, 0.0, 0.0, 0.0, 800.0, "Execução", "Pendente"),
        (10, 10, 10, "01/04/2026", "Pane elétrica total.", "", "", 1000.0, 100.0, 0.0, 0.0, 900.0, "Orçamento", "Pendente")
    ]
    cur.executemany("""INSERT INTO service_order (
        order_id, client_id, vehicle_id, issue_date, service_description, notes, internal_notes, 
        total_value, discount, tax, other_fees, net_value, operational_status, financial_status
    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", orders)

    order_items = [
        (1, 1, 150.0, 1, 150.0), (1, 3, 25.0, 1, 25.0),
        (2, 1, 150.0, 1, 150.0),
        (3, 1, 150.0, 1, 150.0), (3, 2, 365.0, 1, 365.0),
        (4, 7, 220.0, 1, 220.0), (4, 1, 150.0, 1, 150.0),
        (5, 8, 850.0, 1, 850.0), (5, 1, 150.0, 2, 300.0), (5, 9, 25.0, 2, 50.0),
        (6, 1, 150.0, 2, 300.0),
        (7, 1, 150.0, 1, 150.0),
        (8, 3, 25.0, 4, 100.0), (8, 6, 10.0, 20, 200.0), (8, 1, 150.0, 1, 150.0),
        (9, 10, 650.0, 1, 650.0), (9, 1, 150.0, 1, 150.0),
        (10, 1, 150.0, 4, 600.0), (10, 4, 40.0, 10, 400.0)
    ]
    cur.executemany("INSERT INTO order_item (order_id, product_id, unit_price, quantity, subtotal) VALUES (?,?,?,?,?)", order_items)
    
    con.commit()
    print("Dados de teste inseridos com sucesso!")

def create_db():
    try:
        con = sqlite3.connect(DB_PATH)
        con.execute("PRAGMA foreign_keys = ON;") 
        cur = con.cursor()
        
        cur.execute("""CREATE TABLE IF NOT EXISTS supplier(
            supplier_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            name TEXT NOT NULL, 
            contact TEXT, 
            description TEXT
        )""")
        
        cur.execute("""CREATE TABLE IF NOT EXISTS category(
            category_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            name TEXT NOT NULL UNIQUE
        )""")
        
        cur.execute("""CREATE TABLE IF NOT EXISTS product(
            product_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            category_id INTEGER, 
            supplier_id INTEGER, 
            name TEXT NOT NULL, 
            price REAL NOT NULL DEFAULT 0.0, 
            quantity INTEGER NOT NULL DEFAULT 0, 
            min_stock INTEGER NOT NULL DEFAULT 5,
            status TEXT DEFAULT 'Ativo', 
            type TEXT, 
            unit TEXT,
            FOREIGN KEY(category_id) REFERENCES category(category_id) ON DELETE SET NULL,
            FOREIGN KEY(supplier_id) REFERENCES supplier(supplier_id) ON DELETE SET NULL
        )""")

        cur.execute("""CREATE TABLE IF NOT EXISTS client(
            client_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            name TEXT NOT NULL, 
            contact TEXT, 
            cpf_cnpj TEXT UNIQUE, 
            address TEXT
        )""")

        cur.execute("""CREATE TABLE IF NOT EXISTS vehicle(
            vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            client_id INTEGER, 
            model TEXT, 
            plate TEXT, 
            FOREIGN KEY(client_id) REFERENCES client(client_id) ON DELETE RESTRICT
        )""")

        cur.execute("""CREATE TABLE IF NOT EXISTS service_order(
            order_id INTEGER PRIMARY KEY, 
            client_id INTEGER, 
            vehicle_id INTEGER, 
            issue_date TEXT, 
            service_description TEXT, 
            notes TEXT, 
            internal_notes TEXT, 
            total_value REAL DEFAULT 0.0, 
            discount REAL DEFAULT 0.0, 
            tax REAL DEFAULT 0.0, 
            other_fees REAL DEFAULT 0.0, 
            net_value REAL DEFAULT 0.0, 
            operational_status TEXT,
            financial_status TEXT,
            FOREIGN KEY(client_id) REFERENCES client(client_id) ON DELETE RESTRICT,
            FOREIGN KEY(vehicle_id) REFERENCES vehicle(vehicle_id) ON DELETE RESTRICT
        )""")

        cur.execute("""CREATE TABLE IF NOT EXISTS order_item(
            item_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            order_id INTEGER, 
            product_id INTEGER, 
            quantity INTEGER NOT NULL DEFAULT 1, 
            unit_price REAL NOT NULL DEFAULT 0.0, 
            subtotal REAL NOT NULL DEFAULT 0.0,
            FOREIGN KEY(order_id) REFERENCES service_order(order_id) ON DELETE CASCADE,
            FOREIGN KEY(product_id) REFERENCES product(product_id) ON DELETE RESTRICT
        )""")

        cur.execute("CREATE INDEX IF NOT EXISTS idx_client_name ON client(name);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_vehicle_plate ON vehicle(plate);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_product_name ON product(name);")

        cur.execute("INSERT OR IGNORE INTO category (name) VALUES ('Peças')")
        cur.execute("INSERT OR IGNORE INTO category (name) VALUES ('Serviços')")
        
        con.commit()
        populate_dummy_data(con, cur)
        con.close()
    except sqlite3.Error as e:
        print(f"Erro no banco de dados: {e}")

if __name__ == "__main__":
    create_db()