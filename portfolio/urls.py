from django.urls import path
from . import views

urlpatterns = [
    # Étape 3 : Dashboard & CRUD
    path('', views.dashboard, name='dashboard'),
    path('ajouter/', views.ajouter_investissement, name='ajouter_investissement'),
    path('modifier/<int:pk>/', views.modifier_investissement, name='modifier_investissement'),
    path('supprimer/<int:pk>/', views.supprimer_investissement, name='supprimer_investissement'),
    path('categories/', views.gerer_categories, name='categories'),

    # Étape 4 : API & Export
    path('api/actifs/', views.api_actifs_json, name='api_actifs'),
    path('export/csv/', views.exporter_csv, name='exporter_csv'),

    # Étape 5 : Visualisation, Historique, Performance, PDF
    path('visualisations/', views.visualisations, name='visualisations'),
    path('historique/', views.historique_prix, name='historique_prix'),
    path('performance/', views.performance, name='performance'),
    path('rapport/pdf/', views.generer_rapport_pdf, name='generer_pdf'),
]
