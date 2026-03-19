"""
Asset Manager Pro — views.py complet
Étapes 3, 4 et 5 : Dashboard, API, CSV, Graphiques, Historique, Performance, Rapport PDF
"""
import csv
import json
import math
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.db.models import Count
from .models import Investissement, Categorie
from .forms import InvestissementForm, CategorieForm


# ================================================================
# Dashboard analytique
# ================================================================

@login_required
def dashboard(request):
    investissements   = Investissement.objects.select_related('categorie').all()
    categories        = Categorie.objects.annotate(nb=Count('investissement'))
    total_investi     = sum(inv.valeur_investie() for inv in investissements)
    total_actuel      = sum(inv.valeur_actuelle() for inv in investissements)
    plus_value_totale = total_actuel - total_investi
    variation_globale = ((total_actuel - total_investi) / total_investi * 100) if total_investi > 0 else 0
    revenus_dividendes = sum(inv.revenu_dividendes() for inv in investissements)

    repartition = []
    for cat in categories:
        invs   = investissements.filter(categorie=cat)
        valeur = sum(i.valeur_actuelle() for i in invs)
        repartition.append({
            'categorie':   cat,
            'valeur':      valeur,
            'pourcentage': round((valeur / total_actuel * 100) if total_actuel > 0 else 0, 1),
        })

    return render(request, 'dashboard.html', {
        'investissements':   investissements,
        'categories':        categories,
        'total_investi':     total_investi,
        'total_actuel':      total_actuel,
        'plus_value_totale': plus_value_totale,
        'variation_globale': variation_globale,
        'repartition':       repartition,
        'revenus_dividendes': revenus_dividendes,
        'nb_actifs':         investissements.count(),
    })


@login_required
def ajouter_investissement(request):
    if request.method == 'POST':
        form = InvestissementForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Actif ajouté avec succès !")
            return redirect('dashboard')
    else:
        form = InvestissementForm()
    return render(request, 'form_investissement.html', {'form': form, 'titre': 'Ajouter un actif'})


@login_required
def modifier_investissement(request, pk):
    investissement = get_object_or_404(Investissement, pk=pk)
    if request.method == 'POST':
        form = InvestissementForm(request.POST, instance=investissement)
        if form.is_valid():
            form.save()
            messages.success(request, f"✅ {investissement.nom} mis à jour !")
            return redirect('dashboard')
    else:
        form = InvestissementForm(instance=investissement)
    return render(request, 'form_investissement.html', {
        'form': form, 'titre': f'Modifier : {investissement.nom}'
    })


@login_required
def supprimer_investissement(request, pk):
    investissement = get_object_or_404(Investissement, pk=pk)
    if request.method == 'POST':
        nom = investissement.nom
        investissement.delete()
        messages.warning(request, f"🗑️ {nom} supprimé.")
        return redirect('dashboard')
    return render(request, 'confirmer_suppression.html', {'investissement': investissement})


@login_required
def gerer_categories(request):
    categories = Categorie.objects.annotate(nb=Count('investissement'))
    if request.method == 'POST':
        form = CategorieForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Catégorie créée !")
            return redirect('categories')
    else:
        form = CategorieForm()
    return render(request, 'categories.html', {'categories': categories, 'form': form})


# ================================================================
# API JSON & Export CSV
# ================================================================

@login_required
def api_actifs_json(request):
    investissements = Investissement.objects.select_related('categorie').all()
    data = [{
        'id':               inv.id,
        'nom':              inv.nom,
        'symbole':          inv.symbole,
        'categorie':        inv.categorie.nom,
        'quantite':         inv.quantite,
        'prix_achat':       float(inv.prix_achat),
        'prix_actuel':      float(inv.prix_actuel),
        'valeur_investie':  round(inv.valeur_investie(), 2),
        'valeur_actuelle':  round(inv.valeur_actuelle(), 2),
        'plus_value':       round(inv.plus_value(), 2),
        'variation_pct':    round(inv.variation_pct(), 2),
        'rendement_annuel': round(inv.rendement_annuel(), 2),
        'date_acquisition': str(inv.date_acquisition),
    } for inv in investissements]

    return JsonResponse({
        'status':        'success',
        'count':         len(data),
        'portefeuille':  data,
        'total_investi': round(sum(i['valeur_investie'] for i in data), 2),
        'total_actuel':  round(sum(i['valeur_actuelle'] for i in data), 2),
    }, json_dumps_params={'ensure_ascii': False, 'indent': 2})


@login_required
def exporter_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="portefeuille.csv"'
    response.write('\ufeff')
    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'Nom', 'Symbole', 'Catégorie', 'Quantité',
        'Prix Achat (€)', 'Prix Actuel (€)',
        'Valeur Investie (€)', 'Valeur Actuelle (€)',
        'Plus-Value (€)', 'Variation (%)',
        'Dividende/unité (€)', 'Revenu Dividendes (€)',
        'Rendement (%)', 'Date Acquisition'
    ])
    for inv in Investissement.objects.select_related('categorie').all():
        writer.writerow([
            inv.nom, inv.symbole or '-', inv.categorie.nom, inv.quantite,
            f"{float(inv.prix_achat):.2f}", f"{float(inv.prix_actuel):.2f}",
            f"{inv.valeur_investie():.2f}", f"{inv.valeur_actuelle():.2f}",
            f"{inv.plus_value():.2f}", f"{inv.variation_pct():.2f}%",
            f"{float(inv.dividende):.2f}", f"{inv.revenu_dividendes():.2f}",
            f"{inv.rendement_annuel():.2f}%", str(inv.date_acquisition),
        ])
    return response


# ================================================================
# Visualisation — graphiques Chart.js
# ================================================================

@login_required
def visualisations(request):
    investissements = Investissement.objects.select_related('categorie').all()
    categories      = Categorie.objects.annotate(nb=Count('investissement'))
    total_actuel    = sum(i.valeur_actuelle() for i in investissements)
    total_investi   = sum(i.valeur_investie() for i in investissements)

    repartition = []
    for cat in categories:
        invs   = investissements.filter(categorie=cat)
        valeur = sum(i.valeur_actuelle() for i in invs)
        repartition.append({
            'categorie':   cat,
            'valeur':      round(valeur, 2),
            'pourcentage': round((valeur / total_actuel * 100) if total_actuel > 0 else 0, 1),
        })

    # Données Chart.js — camembert
    pie_labels = [r['categorie'].nom for r in repartition]
    pie_values = [r['valeur'] for r in repartition]
    pie_colors = [r['categorie'].couleur for r in repartition]

    # Données Chart.js — barres performance (triées)
    invs_tries = sorted(investissements, key=lambda i: i.variation_pct(), reverse=True)
    bar_labels = [inv.symbole or inv.nom[:10] for inv in invs_tries]
    bar_values = [round(inv.variation_pct(), 1) for inv in invs_tries]
    bar_colors = ['#16a34a' if inv.est_profitable() else '#dc2626' for inv in invs_tries]

    # Données Chart.js — courbe évolution 12 mois simulée
    mois = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun', 'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']
    courbe_valeurs  = []
    courbe_investis = []
    for i in range(12):
        ratio  = (total_actuel / total_investi) if total_investi > 0 else 1
        factor = 1 + (i / 11) * (ratio - 1)
        noise  = math.sin(i * 0.8) * total_investi * 0.015
        courbe_valeurs.append(round(total_investi * factor + noise, 2))
        courbe_investis.append(round(total_investi, 2))

    return render(request, 'visualisation.html', {
        'investissements': investissements,
        'repartition':     repartition,
        'total_actuel':    total_actuel,
        'total_investi':   total_investi,
        'pie_labels':      json.dumps(pie_labels,  ensure_ascii=False),
        'pie_values':      json.dumps(pie_values),
        'pie_colors':      json.dumps(pie_colors),
        'bar_labels':      json.dumps(bar_labels,  ensure_ascii=False),
        'bar_values':      json.dumps(bar_values),
        'bar_colors':      json.dumps(bar_colors),
        'courbe_mois':     json.dumps(mois),
        'courbe_valeurs':  json.dumps(courbe_valeurs),
        'courbe_investis': json.dumps(courbe_investis),
    })


# ================================================================
# Historique de prix par actif
# ================================================================

@login_required
def historique_prix(request):
    investissements  = Investissement.objects.select_related('categorie').all()
    actif_id         = request.GET.get('actif')
    actif_selectionne = get_object_or_404(Investissement, pk=actif_id) if actif_id else investissements.first()

    mois = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun', 'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']
    historique = []
    if actif_selectionne:
        p_achat  = float(actif_selectionne.prix_achat)
        p_actuel = float(actif_selectionne.prix_actuel)
        for i, m in enumerate(mois):
            trend = p_achat + (p_actuel - p_achat) * (i / 11)
            noise = math.sin(i * 2.5 + actif_selectionne.id) * p_achat * 0.04
            historique.append({'mois': m, 'prix': round(trend + noise, 2)})

    return render(request, 'historique.html', {
        'investissements':   investissements,
        'actif_selectionne': actif_selectionne,
        'historique_json':   json.dumps(historique),
        'prix_achat_json':   json.dumps(float(actif_selectionne.prix_achat) if actif_selectionne else 0),
        'couleur':           actif_selectionne.categorie.couleur if actif_selectionne else '#3b82f6',
    })


# ================================================================
# Performance & classement
# ================================================================

@login_required
def performance(request):
    investissements  = list(Investissement.objects.select_related('categorie').all())
    invs_tries       = sorted(investissements, key=lambda i: i.variation_pct(), reverse=True)
    total_investi    = sum(i.valeur_investie() for i in investissements)
    total_actuel     = sum(i.valeur_actuelle() for i in investissements)

    return render(request, 'performance.html', {
        'investissements': invs_tries,
        'total_investi':   total_investi,
        'total_actuel':    total_actuel,
        'plus_value':      total_actuel - total_investi,
    })


# ================================================================
# Rapport PDF — ReportLab
# ================================================================

@login_required
def generer_rapport_pdf(request):
    from django.utils import timezone

    investissements = Investissement.objects.select_related('categorie').all()
    total_investi   = sum(i.valeur_investie() for i in investissements)
    total_actuel    = sum(i.valeur_actuelle() for i in investissements)
    plus_value      = total_actuel - total_investi
    dividendes      = sum(i.revenu_dividendes() for i in investissements)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="rapport_{timezone.now().strftime("%Y%m%d")}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # En-tête
    p.setFillColor(colors.HexColor('#0f172a'))
    p.rect(0, height - 90, width, 90, fill=1, stroke=0)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 20)
    p.drawString(50, height - 40, "Asset Manager Pro")
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.HexColor('#94a3b8'))
    p.drawString(50, height - 58, "Rapport Patrimonial Complet")
    p.drawString(50, height - 73, f"Généré le {timezone.now().strftime('%d/%m/%Y à %H:%M')}")

    # Résumé
    y = height - 120
    p.setFont("Helvetica-Bold", 13)
    p.setFillColor(colors.HexColor('#0f172a'))
    p.drawString(50, y, "Résumé du Patrimoine")
    p.line(50, y - 6, width - 50, y - 6)
    y -= 28

    for label, valeur, couleur in [
        ("Capital investi",  f"{total_investi:,.2f} €", '#64748b'),
        ("Valeur actuelle",  f"{total_actuel:,.2f} €",  '#0d6efd'),
        ("Plus-value",       f"{plus_value:+,.2f} €",   '#16a34a' if plus_value >= 0 else '#dc2626'),
        ("Dividendes/an",    f"{dividendes:,.2f} €",    '#7c3aed'),
    ]:
        p.setFont("Helvetica", 10)
        p.setFillColor(colors.HexColor('#374151'))
        p.drawString(50, y, f"{label} :")
        p.setFont("Helvetica-Bold", 10)
        p.setFillColor(colors.HexColor(couleur))
        p.drawString(230, y, valeur)
        y -= 22

    # Tableau actifs
    y -= 14
    p.setFont("Helvetica-Bold", 13)
    p.setFillColor(colors.HexColor('#0f172a'))
    p.drawString(50, y, "Détail du Portefeuille")
    p.line(50, y - 6, width - 50, y - 6)
    y -= 22

    col_x   = [50, 175, 250, 315, 380, 448, 508]
    headers = ["Actif", "Catégorie", "Quantité", "Prix Achat", "Prix Actuel", "Valeur", "Variation"]

    p.setFillColor(colors.HexColor('#f1f5f9'))
    p.rect(45, y - 14, width - 90, 18, fill=1, stroke=0)
    p.setFont("Helvetica-Bold", 8)
    p.setFillColor(colors.HexColor('#64748b'))
    for h, x in zip(headers, col_x):
        p.drawString(x, y - 8, h)
    y -= 20

    for i, inv in enumerate(investissements):
        if y < 80:
            p.showPage()
            y = height - 60
        if i % 2 == 0:
            p.setFillColor(colors.HexColor('#fafafa'))
            p.rect(45, y - 13, width - 90, 17, fill=1, stroke=0)

        vp   = inv.variation_pct()
        vp_c = '#16a34a' if vp > 0 else '#dc2626'
        arrow = '↑' if inv.est_profitable() else '↓'

        p.setFont("Helvetica-Bold", 8)
        p.setFillColor(colors.black)
        p.drawString(col_x[0], y - 7, inv.nom[:22])
        p.setFont("Helvetica", 8)
        p.setFillColor(colors.HexColor('#64748b'))
        p.drawString(col_x[1], y - 7, inv.categorie.nom)
        p.drawString(col_x[2], y - 7, str(inv.quantite))
        p.setFillColor(colors.black)
        p.drawString(col_x[3], y - 7, f"{float(inv.prix_achat):.2f} €")
        p.drawString(col_x[4], y - 7, f"{float(inv.prix_actuel):.2f} €")
        p.setFont("Helvetica-Bold", 8)
        p.drawString(col_x[5], y - 7, f"{inv.valeur_actuelle():,.0f} €")
        p.setFillColor(colors.HexColor(vp_c))
        p.drawString(col_x[6], y - 7, f"{arrow} {vp:+.1f}%")
        p.setStrokeColor(colors.HexColor('#f1f5f9'))
        p.line(45, y - 14, width - 45, y - 14)
        y -= 18

    # Total
    p.setFillColor(colors.HexColor('#e2e8f0'))
    p.rect(45, y - 13, width - 90, 17, fill=1, stroke=0)
    p.setFont("Helvetica-Bold", 9)
    p.setFillColor(colors.black)
    p.drawString(50, y - 7, "TOTAL")
    p.drawString(col_x[5], y - 7, f"{total_actuel:,.0f} €")
    p.setFillColor(colors.HexColor('#16a34a' if plus_value >= 0 else '#dc2626'))
    p.drawString(col_x[6], y - 7, f"{plus_value:+,.0f} €")

    # Répartition
    y -= 45
    if y < 150:
        p.showPage()
        y = height - 60

    p.setFont("Helvetica-Bold", 13)
    p.setFillColor(colors.HexColor('#0f172a'))
    p.drawString(50, y, "Répartition par Catégorie")
    p.line(50, y - 6, width - 50, y - 6)
    y -= 22

    cats = {}
    for inv in investissements:
        c = inv.categorie.nom
        cats[c] = {'valeur': cats.get(c, {}).get('valeur', 0) + inv.valeur_actuelle(), 'couleur': inv.categorie.couleur}

    for c, d in sorted(cats.items(), key=lambda x: -x[1]['valeur']):
        pct   = (d['valeur'] / total_actuel * 100) if total_actuel > 0 else 0
        bar_w = (width - 260) * (pct / 100)
        p.setFont("Helvetica", 9)
        p.setFillColor(colors.black)
        p.drawString(50, y, c)
        p.drawString(width - 130, y, f"{d['valeur']:,.0f} €")
        p.setFont("Helvetica-Bold", 9)
        p.drawString(width - 60, y, f"{pct:.1f}%")
        p.setFillColor(colors.HexColor('#e2e8f0'))
        p.rect(160, y - 2, width - 310, 8, fill=1, stroke=0)
        p.setFillColor(colors.HexColor(d['couleur']))
        p.rect(160, y - 2, bar_w, 8, fill=1, stroke=0)
        y -= 22

    # Pied de page
    p.setFont("Helvetica", 7)
    p.setFillColor(colors.HexColor('#94a3b8'))
    p.drawString(50, 30, "Rapport généré automatiquement — ne constitue pas un conseil en investissement.")
    p.drawString(50, 18, f"© Asset Manager Pro {timezone.now().strftime('%Y')}")

    p.save()
    return response
