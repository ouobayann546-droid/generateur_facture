import os
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from datetime import datetime


def generer_pdf(numero, facture):

    dossier = "factures"
    if not os.path.exists(dossier):
        os.makedirs(dossier)

    nom_fichier = f"{dossier}/facture_{numero}.pdf"

    largeur = 80 * mm
    hauteur = 400 * mm

    c = canvas.Canvas(nom_fichier, pagesize=(largeur, hauteur))

    y = hauteur - 20

    # ================= HEADER =================
    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(largeur / 2, y, "SALIM TECH")
    y -= 15

    c.setFont("Helvetica", 8)
    c.drawCentredString(largeur / 2, y, "Ouagadougou - Burkina Faso")
    y -= 10
    c.drawCentredString(largeur / 2, y, "Tel: 56162980")
    y -= 15

    c.line(10, y, largeur - 10, y)
    y -= 15

    # ================= INFOS =================
    date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    c.setFont("Helvetica", 8)

    c.drawString(10, y, f"Facture N°: {numero}")
    y -= 10

    c.drawString(10, y, f"Client: {facture.client}")  # ✅ NOM DU CLIENT REMIS
    y -= 10

    c.drawString(10, y, f"Date: {date_str}")
    y -= 15

    c.line(10, y, largeur - 10, y)
    y -= 15

    # ================= ARTICLES =================
    c.setFont("Helvetica", 8)

    total_general = 0

    for item in facture.items:
        total_ligne = item.total()
        total_general += total_ligne

        c.drawString(10, y, item.nom)
        y -= 10

        c.drawString(15, y, f"{item.quantite} x {item.prix:.0f} FCFA")
        c.drawRightString(largeur - 10, y, f"{total_ligne:.0f} FCFA")
        y -= 15

        if y < 40:
            c.showPage()
            c.setFont("Helvetica", 8)
            y = hauteur - 20

    c.line(10, y, largeur - 10, y)
    y -= 15

    # ================= TOTAL =================
    c.setFont("Helvetica-Bold", 10)
    c.drawString(10, y, "TOTAL")
    c.drawRightString(largeur - 10, y, f"{total_general:.0f} FCFA")
    y -= 20

    # ================= FOOTER =================
    c.setFont("Helvetica", 8)
    c.drawCentredString(largeur / 2, y, "Merci pour votre achat")
    y -= 10
    c.drawCentredString(largeur / 2, y, "A bientot !")
    y -= 15

    c.drawCentredString(largeur / 2, y, "------------------------------")

    c.save()

    return nom_fichier
