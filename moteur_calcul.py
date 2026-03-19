"""
Étape 1 : Algorithmique & POO
Moteur de calcul pour Asset Manager Pro
"""


class Actif:
    """Classe de base représentant un actif financier."""

    def __init__(self, nom: str, quantite: float, prix_unitaire: float):
        self.nom = nom
        self.quantite = quantite
        self.prix_unitaire = prix_unitaire

    def valeur_totale(self) -> float:
        """Retourne la valeur totale de l'actif (quantite * prix_unitaire)."""
        return self.quantite * self.prix_unitaire

    def __str__(self):
        return f"{self.nom} | Qté: {self.quantite} | Prix: {self.prix_unitaire:.2f}€ | Total: {self.valeur_totale():.2f}€"


class Action(Actif):
    """
    Sous-classe d'Actif représentant une action boursière.
    Ajoute la notion de dividende annuel.
    """

    def __init__(self, nom: str, quantite: float, prix_unitaire: float, dividende: float):
        super().__init__(nom, quantite, prix_unitaire)
        self.dividende = dividende  # dividende annuel par action en €

    def rendement_annuel(self) -> float:
        """
        Calcule le rendement annuel en %.
        Formule : (dividende / prix_unitaire) * 100
        """
        if self.prix_unitaire == 0:
            return 0.0
        return (self.dividende / self.prix_unitaire) * 100

    def revenu_dividendes(self) -> float:
        """Retourne le revenu total des dividendes pour toutes les actions détenues."""
        return self.dividende * self.quantite

    def __str__(self):
        base = super().__str__()
        return f"{base} | Dividende: {self.dividende:.2f}€ | Rendement: {self.rendement_annuel():.2f}%"


class Crypto(Actif):
    """Sous-classe représentant une crypto-monnaie."""

    def __init__(self, nom: str, quantite: float, prix_unitaire: float, symbole: str):
        super().__init__(nom, quantite, prix_unitaire)
        self.symbole = symbole

    def __str__(self):
        base = super().__str__()
        return f"{base} | Symbole: {self.symbole}"


class Portefeuille:
    """Gère un ensemble d'actifs financiers."""

    def __init__(self, proprietaire: str):
        self.proprietaire = proprietaire
        self.actifs: list[Actif] = []

    def ajouter_actif(self, actif: Actif):
        self.actifs.append(actif)

    def valeur_totale_portefeuille(self) -> float:
        """Retourne la somme totale de tous les actifs."""
        return sum(actif.valeur_totale() for actif in self.actifs)

    def afficher_resume(self):
        print(f"\n{'='*60}")
        print(f"  Portefeuille de : {self.proprietaire}")
        print(f"{'='*60}")
        for actif in self.actifs:
            print(f"  → {actif}")
        print(f"{'='*60}")
        print(f"  VALEUR TOTALE : {self.valeur_totale_portefeuille():.2f}€")
        print(f"{'='*60}\n")


# --- Test du moteur ---
if __name__ == "__main__":
    p = Portefeuille("Alice Dupont")

    a1 = Action("Apple Inc.", quantite=10, prix_unitaire=185.50, dividende=0.96)
    a2 = Action("TotalEnergies", quantite=20, prix_unitaire=58.30, dividende=2.87)
    c1 = Crypto("Bitcoin", quantite=0.5, prix_unitaire=62000, symbole="BTC")
    c2 = Crypto("Ethereum", quantite=3, prix_unitaire=3200, symbole="ETH")
    actif_base = Actif("Or (gr)", quantite=100, prix_unitaire=60.50)

    p.ajouter_actif(a1)
    p.ajouter_actif(a2)
    p.ajouter_actif(c1)
    p.ajouter_actif(c2)
    p.ajouter_actif(actif_base)

    p.afficher_resume()

    print(f"Rendement annuel Apple : {a1.rendement_annuel():.2f}%")
    print(f"Revenus dividendes TotalEnergies : {a2.revenu_dividendes():.2f}€")
