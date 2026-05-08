from datetime import datetime
from typing import List

class Item:
    def __init__(self, nom: str, quantite: int, prix: float):
        self.nom = nom
        self.quantite = quantite
        self.prix = prix

    def total(self) -> float:
        return self.quantite * self.prix


class Facture:
    def __init__(self, client: str, items: List[Item] = None):
        self.client = client
        self.items = items if items is not None else []
        self.date = datetime.now().strftime("%d/%m/%Y")

    def ajouter_item(self, item: Item):
        self.items.append(item)

    def total_facture(self) -> float:
        return sum(item.total() for item in self.items)

    def total_tva(self, taux=0.18):
        return self.total_facture() * taux

def total_avec_tva(self, taux=0.18):
    return self.total_facture() * (1 + taux)

