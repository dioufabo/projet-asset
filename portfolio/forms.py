from django import forms
from .models import Investissement, Categorie


class InvestissementForm(forms.ModelForm):
    class Meta:
        model = Investissement
        fields = ['nom', 'symbole', 'categorie', 'quantite', 'prix_achat', 'prix_actuel',
                  'date_acquisition', 'dividende', 'notes']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Apple Inc.'}),
            'symbole': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: AAPL'}),
            'categorie': forms.Select(attrs={'class': 'form-select'}),
            'quantite': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.00001'}),
            'prix_achat': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'prix_actuel': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'date_acquisition': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'dividende': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'nom': "Nom de l'actif",
            'symbole': 'Symbole (optionnel)',
            'prix_achat': "Prix d'achat (€)",
            'prix_actuel': 'Prix actuel du marché (€)',
            'quantite': 'Quantité',
            'date_acquisition': "Date d'acquisition",
            'dividende': 'Dividende annuel par unité (€)',
            'notes': 'Notes (optionnel)',
        }


class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ['nom', 'icone', 'couleur']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Bourse'}),
            'icone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '📈'}),
            'couleur': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
        }
