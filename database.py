import sqlite3
from datetime import datetime

DB_FILE = "factures.db"


# -------------------------
# Connexion
# -------------------------
def get_connection():
    return sqlite3.connect(DB_FILE)


# -------------------------
# Création des tables
# -------------------------
def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Table factures
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS factures (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client TEXT,
        total REAL,
        date TEXT
    )
    """)

    # Table produits
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        facture_id INTEGER,
        nom TEXT,
        quantite INTEGER,
        prix_unit REAL,
        FOREIGN KEY(facture_id) REFERENCES factures(id)
    )
    """)

    conn.commit()
    conn.close()


# -------------------------
# Prochain numéro facture
# -------------------------
def get_next_facture_numero():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT MAX(id) FROM factures")
    result = cursor.fetchone()[0]

    conn.close()

    if result is None:
        return 1
    else:
        return result + 1


# -------------------------
# Sauvegarde facture
# -------------------------
def sauvegarder_facture(facture):
    conn = get_connection()
    cursor = conn.cursor()

    total = sum(item.quantite * item.prix for item in facture.items)
    date = datetime.now().strftime("%d/%m/%Y %H:%M")

    # Insertion facture
    cursor.execute(
        "INSERT INTO factures (client, total, date) VALUES (?, ?, ?)",
        (facture.client, total, date)
    )

    facture_id = cursor.lastrowid

    # Insertion produits
    for item in facture.items:
        cursor.execute(
            "INSERT INTO items (facture_id, nom, quantite, prix_unit) VALUES (?, ?, ?, ?)",
            (facture_id, item.nom, item.quantite, item.prix)
        )

    conn.commit()
    conn.close()

    return facture_id
