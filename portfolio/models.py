"""
Étape 2 : Persistance des données
Models Django pour Asset Manager Pro
"""
from django.db import models
from django.utils import timezone


class Categorie(models.Model):
    """Catégorie d'actif : Bourse, Crypto, Immobilier, Épargne..."""
    nom = models.CharField(max_length=100, unique=True)
    icone = models.CharField(max_length=10, default='📦')  # Emoji pour l'UI
    couleur = models.CharField(max_length=7, default='#6c757d')  # Couleur hex Bootstrap

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['nom']

    def __str__(self):
        return f"{self.icone} {self.nom}"

    def nombre_investissements(self):
        return self.investissement_set.count()


class Investissement(models.Model):
    """
    Représente un actif financier dans le portefeuille.
    Étape 2 : version base de données de la classe Actif Python.
    """
    nom = models.CharField(max_length=200, verbose_name="Nom de l'actif")
    prix_achat = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Prix d'achat unitaire (€)"
    )
    prix_actuel = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Prix actuel du marché (€)",
        default=0
    )
    quantite = models.FloatField(verbose_name="Quantité détenue")
    date_acquisition = models.DateField(
        default=timezone.now,
        verbose_name="Date d'acquisition"
    )
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.CASCADE,
        verbose_name="Catégorie"
    )
    symbole = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        verbose_name="Symbole (ex: BTC, AAPL)"
    )
    dividende = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Dividende annuel par unité (€)"
    )
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Investissement"
        verbose_name_plural = "Investissements"
        ordering = ['-date_acquisition']

    def __str__(self):
        return f"{self.nom} ({self.quantite} unités)"

    # --- Méthodes de calcul (logique métier) ---

    def valeur_investie(self):
        """Valeur totale au prix d'achat : prix_achat * quantite"""
        return float(self.prix_achat) * self.quantite

    def valeur_actuelle(self):
        """Valeur totale au prix actuel du marché"""
        return float(self.prix_actuel) * self.quantite

    def plus_value(self):
        """Plus-value ou moins-value : valeur_actuelle - valeur_investie"""
        return self.valeur_actuelle() - self.valeur_investie()

    def variation_pct(self):
        """Variation en pourcentage par rapport au prix d'achat"""
        if self.prix_achat == 0:
            return 0
        return ((float(self.prix_actuel) - float(self.prix_achat)) / float(self.prix_achat)) * 100

    def est_profitable(self):
        """Retourne True si l'actif a gagné plus de 10%"""
        return self.variation_pct() > 10

    def rendement_annuel(self):
        """Rendement dividende annuel en %"""
        if self.prix_achat == 0:
            return 0
        return (float(self.dividende) / float(self.prix_achat)) * 100

    def revenu_dividendes(self):
        """Revenus totaux des dividendes"""
        return float(self.dividende) * self.quantite
