from django.contrib import admin
from .models import Categorie, Investissement


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ['icone', 'nom', 'nombre_investissements']
    search_fields = ['nom']


@admin.register(Investissement)
class InvestissementAdmin(admin.ModelAdmin):
    list_display = ['nom', 'symbole', 'categorie', 'quantite', 'prix_achat', 'prix_actuel', 'date_acquisition']
    list_filter = ['categorie', 'date_acquisition']
    search_fields = ['nom', 'symbole']
    list_editable = ['prix_actuel']
