"""
Données de démonstration - Superette Manager
Données fictives réalistes (Algérie)
"""
import sqlite3
import random
from datetime import datetime, timedelta

def init_demo_db(db_path="demo_superette.db"):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    c = conn.cursor()

    # ── Tables ──────────────────────────────────────────────
    c.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prix_achat REAL DEFAULT 0,
            prix_vente REAL DEFAULT 0,
            stock INTEGER DEFAULT 0,
            category_id INTEGER,
            deleted INTEGER DEFAULT 0,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            telephone TEXT,
            total_dette REAL DEFAULT 0,
            total_paye REAL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            telephone TEXT,
            dette REAL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            date DATETIME DEFAULT CURRENT_TIMESTAMP,
            total REAL NOT NULL,
            statut TEXT DEFAULT 'paye',
            FOREIGN KEY (client_id) REFERENCES clients(id)
        );
        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vente_id INTEGER NOT NULL,
            produit_id INTEGER NOT NULL,
            quantite INTEGER NOT NULL,
            prix_unitaire REAL NOT NULL,
            FOREIGN KEY (vente_id) REFERENCES sales(id),
            FOREIGN KEY (produit_id) REFERENCES products(id)
        );
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER NOT NULL,
            date DATETIME DEFAULT CURRENT_TIMESTAMP,
            total REAL NOT NULL,
            statut TEXT DEFAULT 'paye',
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        );
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categorie TEXT NOT NULL,
            description TEXT,
            montant REAL NOT NULL,
            date DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # ── Check if already populated ──────────────────────────
    if c.execute("SELECT COUNT(*) FROM products").fetchone()[0] > 0:
        conn.close()
        return db_path

    # ── Catégories ──────────────────────────────────────────
    cats = ["مشروبات", "مواد غذائية", "ألبان وأجبان", "خبز ومعجنات", "منظفات", "حلويات", "مجمدات"]
    for cat in cats:
        c.execute("INSERT INTO categories (nom) VALUES (?)", (cat,))

    cat_ids = {row[0]: row[1] for row in c.execute("SELECT nom, id FROM categories").fetchall()}

    # ── Produits ─────────────────────────────────────────────
    produits = [
        # (nom, prix_achat, prix_vente, stock, categorie)
        ("كوكا كولا 1L", 80, 100, 48, "مشروبات"),
        ("بيبسي 1.5L", 70, 90, 36, "مشروبات"),
        ("ماء معدني 1.5L", 25, 35, 120, "مشروبات"),
        ("عصير فروتي برتقال", 55, 75, 60, "مشروبات"),
        ("حليب سائل 1L", 90, 110, 80, "ألبان وأجبان"),
        ("جبن قريش 500g", 180, 220, 30, "ألبان وأجبان"),
        ("زبدة رومي 200g", 150, 185, 24, "ألبان وأجبان"),
        ("دقيق 5kg", 280, 320, 50, "مواد غذائية"),
        ("سكر 5kg", 340, 380, 45, "مواد غذائية"),
        ("زيت سونطور 5L", 850, 950, 24, "مواد غذائية"),
        ("معكرونة بيبان 500g", 65, 80, 100, "مواد غذائية"),
        ("أرز 5kg", 600, 680, 30, "مواد غذائية"),
        ("طماطم مركزة", 55, 70, 60, "مواد غذائية"),
        ("خبز شعبي", 15, 20, 200, "خبز ومعجنات"),
        ("كاواط", 35, 50, 80, "خبز ومعجنات"),
        ("صابون OMO 500g", 120, 150, 40, "منظفات"),
        ("سائل جلي باريزيان", 95, 120, 35, "منظفات"),
        ("شيبس كتاتة", 25, 35, 150, "حلويات"),
        ("بسكويت لو بوتي", 45, 60, 80, "حلويات"),
        ("شوكولاطة ميلكا", 280, 340, 20, "حلويات"),
        ("بيتزا مجمدة", 450, 550, 15, "مجمدات"),
        ("دجاج مجمد 1kg", 380, 450, 25, "مجمدات"),
        ("ملح الطعام 1kg", 20, 30, 90, "مواد غذائية"),
        ("فلفل أحمر مطحون", 80, 100, 40, "مواد غذائية"),
        ("قهوة عزي", 320, 390, 30, "مشروبات"),
    ]

    prod_ids = []
    for nom, pa, pv, stock, cat in produits:
        cat_id = cat_ids.get(cat)
        c.execute(
            "INSERT INTO products (nom, prix_achat, prix_vente, stock, category_id) VALUES (?,?,?,?,?)",
            (nom, pa, pv, stock, cat_id)
        )
        prod_ids.append(c.lastrowid)

    # ── Clients ──────────────────────────────────────────────
    clients = [
        ("أحمد بن علي", "0551234567", 1500, 8500),
        ("فاطمة زهراء", "0661234567", 0, 12000),
        ("محمد الأمين", "0771234567", 2300, 5600),
        ("سعاد بوطالب", "0551112233", 800, 3200),
        ("كريم مزياني", "0661112233", 0, 15000),
        ("نادية حمداني", "0771112233", 4200, 7800),
        ("عمار بلعيد", "0551234999", 0, 9100),
        ("ليلى بن يوسف", "0661234999", 650, 4400),
    ]
    client_ids = []
    for nom, tel, dette, paye in clients:
        c.execute(
            "INSERT INTO clients (nom, telephone, total_dette, total_paye) VALUES (?,?,?,?)",
            (nom, tel, dette, paye)
        )
        client_ids.append(c.lastrowid)

    # ── Fournisseurs ─────────────────────────────────────────
    suppliers = [
        ("مؤسسة الأمل للتوزيع", "023456789", 15000),
        ("شركة البركة", "024567890", 0),
        ("مورد الجملة الشمال", "025678901", 8500),
        ("مؤسسة النور", "026789012", 0),
    ]
    supp_ids = []
    for nom, tel, dette in suppliers:
        c.execute(
            "INSERT INTO suppliers (nom, telephone, dette) VALUES (?,?,?)",
            (nom, tel, dette)
        )
        supp_ids.append(c.lastrowid)

    # ── Ventes sur 30 jours ──────────────────────────────────
    random.seed(42)
    now = datetime.now()
    for day_offset in range(30):
        date = now - timedelta(days=day_offset)
        nb_ventes = random.randint(8, 25)
        for _ in range(nb_ventes):
            client_id = random.choice(client_ids + [None, None])
            statut = random.choices(['paye', 'impaye'], weights=[85, 15])[0]
            nb_items = random.randint(1, 6)
            items = random.sample(list(zip(prod_ids, produits)), min(nb_items, len(prod_ids)))
            total = 0
            vente_items = []
            for pid, (_, _, pv, _, _) in items:
                qty = random.randint(1, 5)
                total += pv * qty
                vente_items.append((pid, qty, pv))

            vente_date = date.replace(
                hour=random.randint(8, 20),
                minute=random.randint(0, 59)
            ).strftime('%Y-%m-%d %H:%M:%S')

            c.execute(
                "INSERT INTO sales (client_id, date, total, statut) VALUES (?,?,?,?)",
                (client_id, vente_date, total, statut)
            )
            vente_id = c.lastrowid
            for pid, qty, pv in vente_items:
                c.execute(
                    "INSERT INTO sale_items (vente_id, produit_id, quantite, prix_unitaire) VALUES (?,?,?,?)",
                    (vente_id, pid, qty, pv)
                )

    # ── Achats sur 30 jours ──────────────────────────────────
    for day_offset in range(0, 30, 5):
        date = (now - timedelta(days=day_offset)).strftime('%Y-%m-%d %H:%M:%S')
        supp = random.choice(supp_ids)
        total = random.randint(15000, 80000)
        statut = random.choice(['paye', 'partiel', 'impaye'])
        c.execute(
            "INSERT INTO purchases (supplier_id, date, total, statut) VALUES (?,?,?,?)",
            (supp, date, total, statut)
        )

    # ── Dépenses ─────────────────────────────────────────────
    depenses = [
        ("إيجار", "إيجار المحل شهر مارس", 15000),
        ("كهرباء", "فاتورة الكهرباء", 4500),
        ("نقل", "تكاليف النقل والتوصيل", 2000),
        ("صيانة", "صيانة ثلاجة العرض", 3500),
        ("أجور", "أجر العامل", 20000),
    ]
    for cat, desc, montant in depenses:
        offset = random.randint(0, 15)
        date = (now - timedelta(days=offset)).strftime('%Y-%m-%d %H:%M:%S')
        c.execute(
            "INSERT INTO expenses (categorie, description, montant, date) VALUES (?,?,?,?)",
            (cat, desc, montant, date)
        )

    conn.commit()
    conn.close()
    return db_path
