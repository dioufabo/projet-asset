"""
Script pour peupler la base de données avec des données de démonstration.
Usage : python manage.py shell < seed_data.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'asset_manager.settings')
django.setup()

from portfolio.models import Categorie, Investissement
from django.utils import timezone
import datetime

print("🌱 Initialisation des données de démonstration...")

# Catégories
categories_data = [
    {'nom': 'Bourse', 'icone': '📈', 'couleur': '#0d6efd'},
    {'nom': 'Crypto', 'icone': '₿', 'couleur': '#f59e0b'},
    {'nom': 'Immobilier', 'icone': '🏠', 'couleur': '#10b981'},
    {'nom': 'Épargne', 'icone': '🏦', 'couleur': '#8b5cf6'},
]

cats = {}
for c in categories_data:
    obj, created = Categorie.objects.get_or_create(nom=c['nom'], defaults={'icone': c['icone'], 'couleur': c['couleur']})
    cats[c['nom']] = obj
    print(f"  {'✅ Créé' if created else '⏭️  Existant'} : {c['icone']} {c['nom']}")

# Investissements
investissements_data = [
    {
        'nom': 'Apple Inc.', 'symbole': 'AAPL',
        'categorie': cats['Bourse'],
        'quantite': 10, 'prix_achat': 150.00, 'prix_actuel': 185.50,
        'date_acquisition': datetime.date(2023, 1, 15),
        'dividende': 0.96,
    },
    {
        'nom': 'TotalEnergies', 'symbole': 'TTE',
        'categorie': cats['Bourse'],
        'quantite': 25, 'prix_achat': 52.40, 'prix_actuel': 58.30,
        'date_acquisition': datetime.date(2023, 3, 10),
        'dividende': 2.87,
    },
    {
        'nom': 'LVMH', 'symbole': 'MC',
        'categorie': cats['Bourse'],
        'quantite': 2, 'prix_achat': 720.00, 'prix_actuel': 680.00,
        'date_acquisition': datetime.date(2023, 6, 20),
        'dividende': 12.00,
    },
    {
        'nom': 'Bitcoin', 'symbole': 'BTC',
        'categorie': cats['Crypto'],
        'quantite': 0.15, 'prix_achat': 30000, 'prix_actuel': 62000,
        'date_acquisition': datetime.date(2023, 2, 1),
        'dividende': 0,
    },
    {
        'nom': 'Ethereum', 'symbole': 'ETH',
        'categorie': cats['Crypto'],
        'quantite': 2, 'prix_achat': 1800, 'prix_actuel': 3200,
        'date_acquisition': datetime.date(2023, 4, 5),
        'dividende': 0,
    },
    {
        'nom': 'Studio Paris 11e', 'symbole': None,
        'categorie': cats['Immobilier'],
        'quantite': 1, 'prix_achat': 180000, 'prix_actuel': 195000,
        'date_acquisition': datetime.date(2022, 9, 1),
        'dividende': 7200,
        'notes': 'Studio loué 600€/mois. Rendement locatif annuel : 4%.'
    },
    {
        'nom': 'Livret A', 'symbole': None,
        'categorie': cats['Épargne'],
        'quantite': 1, 'prix_achat': 22950, 'prix_actuel': 22950,
        'date_acquisition': datetime.date(2024, 1, 1),
        'dividende': 688.50,
        'notes': 'Taux 3% - Plafond max atteint.'
    },
]

Investissement.objects.all().delete()
for inv_data in investissements_data:
    notes = inv_data.pop('notes', '')
    inv = Investissement.objects.create(**inv_data, notes=notes)
    print(f"  ✅ Actif créé : {inv.nom} (valeur : {inv.valeur_actuelle():.2f} €)")

print(f"\n🎉 Données de démo chargées avec succès !")
print(f"   {Investissement.objects.count()} actifs | {Categorie.objects.count()} catégories")
