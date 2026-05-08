import tkinter as tk
from tkinter import messagebox, ttk
from model import Item, Facture
from pdfgenerateur import generer_pdf
from database import sauvegarder_facture, get_next_facture_numero, create_tables
from PIL import Image, ImageTk
import win32print
import win32api

dernier_fichier = None

# -----------------------------
# Fonctions d'impression
# -----------------------------
def imprimer_pdf_silencieux(fichier, imprimante=None):
    try:
        if imprimante:
            ancienne = win32print.GetDefaultPrinter()
            win32print.SetDefaultPrinter(imprimante)

        win32api.ShellExecute(
            0,
            "print",
            fichier,
            None,
            ".",
            0
        )

        if imprimante:
            win32print.SetDefaultPrinter(ancienne)

    except Exception as e:
        messagebox.showerror("Erreur Impression", str(e))




def imprimer_derniere():
    if dernier_fichier:
        imprimante = imprimante_selectionnee.get()
        imprimer_pdf_silencieux(dernier_fichier, imprimante)
    else:
        messagebox.showwarning("Erreur", "Aucune facture à imprimer.")

def obtenir_imprimantes():
    """Retourne la liste des imprimantes disponibles"""
    imprimantes = []
    for printer in win32print.EnumPrinters(2):
        imprimantes.append(printer[2])
    return imprimantes

# -----------------------------
# Création base de données
# -----------------------------
create_tables()

# -----------------------------
# Variables globales
# -----------------------------
facture_en_cours = None
TVA = 0.18  # 18%

# --- Fenêtre principale ---
root = tk.Tk()
root.title("Générateur de Facture")
root.geometry("1080x720")
root.iconbitmap("logo.ico")
root.config(background="#013237")

# Logo
try:
    image = Image.open("logo.png").resize((120, 120))
    photo = ImageTk.PhotoImage(image)
    label_image = tk.Label(root, image=photo, bg="#013237")
    label_image.image = photo
    label_image.place(relx=1.0, x=-10, y=10, anchor="ne")
except:
    pass

# Titre
Label_title = tk.Label(
    root,
    text="Bienvenue à vous",
    font=("Arial", 40, "bold"),
    fg="black",
    bg="#013237"
)
Label_title.pack(side="top", pady=8)

# --- Frame centrale ---
frame_centre = tk.Frame(root, bg="#013237")
frame_centre.place(relx=0.5, rely=0.5, anchor="center")

imprimantes = obtenir_imprimantes()
imprimante_selectionnee = tk.StringVar()

combo_imprimante = ttk.Combobox(
    frame_centre,
    textvariable=imprimante_selectionnee,
    values=imprimantes,
    state="readonly",
    width=30
)
combo_imprimante.grid(row=7, column=0, columnspan=2, pady=5)

if imprimantes:
    imprimante_selectionnee.set(imprimantes[0])


# Labels et Entries
tk.Label(frame_centre, text="Nom du client", font=("Arial", 20),
bg="#010626", fg="gray").grid(row=0, column=0, pady=5, sticky="w")
entry_client = tk.Entry(frame_centre, font=("Arial", 16))
entry_client.grid(row=0, column=1, pady=5)

tk.Label(frame_centre, text="Produit", font=("Arial", 20),
bg="#010626", fg="white").grid(row=1, column=0, pady=5, sticky="w")
entry_produit = tk.Entry(frame_centre, font=("Arial", 16))
entry_produit.grid(row=1, column=1, pady=5)

tk.Label(frame_centre, text="Quantité", font=("Arial", 20),
         bg="#010626", fg="white").grid(row=2, column=0, pady=5, sticky="w")
entry_quantite = tk.Entry(frame_centre, font=("Arial", 16))
entry_quantite.grid(row=2, column=1, pady=5)

tk.Label(frame_centre, text="Prix unitaire", font=("Arial", 20),
         bg="#010626", fg="white").grid(row=3, column=0, pady=5, sticky="w")
entry_prix = tk.Entry(frame_centre, font=("Arial", 16))
entry_prix.grid(row=3, column=1, pady=5)
tk.Button(
    frame_centre,
    text="Imprimer dernière facture",
    font=("Arial", 14),
    bg="#0A7D2B",
    fg="white",
    command=imprimer_derniere
).grid(row=8, column=0, columnspan=2, pady=10)


# Treeview pour afficher les produits
tree = ttk.Treeview(frame_centre, columns=("Produit", "Quantité", "Prix", "Total"), show="headings", height=8)
tree.heading("Produit", text="Produit")
tree.heading("Quantité", text="Quantité")
tree.heading("Prix", text="Prix")
tree.heading("Total", text="Total")
tree.column("Produit", width=200)
tree.column("Quantité", width=80)
tree.column("Prix", width=100)
tree.column("Total", width=100)
tree.grid(row=4, column=0, columnspan=2, pady=10)

# Label total
label_total = tk.Label(frame_centre, text="Total : 0 FCFA | TTC : 0 FCFA", font=("Arial", 16), bg="#013237", fg="yellow")
label_total.grid(row=5, column=0, columnspan=2, pady=10)

# --- Fonctions ---
def reset_champs(client_reset=False):
    """Reset les champs pour le prochain produit ou client"""
    if client_reset:
        entry_client.delete(0, tk.END)
    entry_produit.delete(0, tk.END)
    entry_quantite.delete(0, tk.END)
    entry_prix.delete(0, tk.END)
    entry_produit.focus()

def maj_tree_total():
    """Met à jour le Treeview et le total"""
    tree.delete(*tree.get_children())
    total_ht = sum(item.total() for item in facture_en_cours.items)
    total_ttc = total_ht * (1 + TVA)
    for item in facture_en_cours.items:
        tree.insert("", tk.END, values=(item.nom, item.quantite, f"{item.prix:.2f}", f"{item.total():.2f}"))
    label_total.config(text=f"Total HT : {total_ht:.2f} FCFA | TTC : {total_ttc:.2f} FCFA")

def ajouter_produit():
    """Ajoute un produit à la facture en cours"""
    global facture_en_cours
    client = entry_client.get().strip()
    produit = entry_produit.get().strip()
    quantite = entry_quantite.get().strip()
    prix = entry_prix.get().strip()

    if not client or not produit or not quantite or not prix:
        messagebox.showwarning("Erreur", "Veuillez remplir tous les champs !")
        return

    try:
        quantite = int(quantite)
        prix = float(prix)
    except:
        messagebox.showwarning("Erreur", "Quantité doit être un entier et prix un nombre !")
        return

    if facture_en_cours is None:
        facture_en_cours = Facture(client)

    item = Item(produit, quantite, prix)
    facture_en_cours.ajouter_item(item)
    maj_tree_total()
    reset_champs(client_reset=False)

def finaliser_facture():
    global facture_en_cours

    # Si aucun produit n'a été ajouté via le bouton Ajouter, on prend le produit actuel
    client = entry_client.get().strip()
    produit = entry_produit.get().strip()
    quantite = entry_quantite.get().strip()
    prix = entry_prix.get().strip()

    if not client:
        messagebox.showwarning("Erreur", "Veuillez entrer le nom du client !")
        return

    # Crée la facture si elle n'existe pas encore
    if facture_en_cours is None:
        facture_en_cours = Facture(client)

    # Si un produit est rempli dans les champs, on l'ajoute
    if produit and quantite and prix:
        try:
            quantite = int(quantite)
            prix = float(prix)
        except:
            messagebox.showwarning("Erreur", "Quantité doit être un entier et prix un nombre !")
            return
        item = Item(produit, quantite, prix)
        facture_en_cours.ajouter_item(item)

    # Vérifie qu'il y a au moins un produit
    if len(facture_en_cours.items) == 0:
        messagebox.showwarning("Erreur", "Aucun produit ajouté !")
        return

    # Génère PDF et sauvegarde
    numero = get_next_facture_numero()
    generer_pdf(numero, facture_en_cours)
    sauvegarder_facture(facture_en_cours)

    messagebox.showinfo("Succès", f"Facture {numero} générée avec succès !")

    # Reset pour un nouveau client
    facture_en_cours = None
    tree.delete(*tree.get_children())
    label_total.config(text="Total : 0 FCFA | TTC : 0 FCFA")
    entry_client.delete(0, tk.END)
    entry_produit.delete(0, tk.END)
    entry_quantite.delete(0, tk.END)
    entry_prix.delete(0, tk.END)
    entry_client.focus()


# --- Boutons ---
tk.Button(frame_centre, text="Ajouter produit", font=("Arial", 16),
bg="#010626", fg="white", command=ajouter_produit).grid(row=6, column=0, pady=10)
tk.Button(frame_centre, text="Finaliser facture", font=("Arial", 16),
bg="#3C17C0", fg="white", command=finaliser_facture).grid(row=6, column=1, pady=10)
root.mainloop()
