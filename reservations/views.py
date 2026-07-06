from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView
from django.urls import reverse_lazy
from django import forms

from .models import Reservation


class ReservationForm(forms.ModelForm):
    """Formulaire personnalisé pour styliser chaque champ (écran 6)."""

    class Meta:
        model = Reservation
        fields = [
            'table', 'client', 'nom_client', 'telephone_client',
            'nombre_personnes', 'date_debut', 'date_fin', 'notes'
        ]
        widgets = {
            'table': forms.Select(attrs={'class': 'form-input'}),
            'client': forms.Select(attrs={'class': 'form-input'}),
            'nom_client': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Nom complet'}),
            'telephone_client': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Téléphone'}),
            'nombre_personnes': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
            'date_debut': forms.DateTimeInput(attrs={'class': 'form-input', 'type': 'datetime-local'}),
            'date_fin': forms.DateTimeInput(attrs={'class': 'form-input', 'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Demande spéciale, occasion...'}),
        }


class ReservationListView(LoginRequiredMixin, ListView):
    """Liste des réservations."""
    model = Reservation
    template_name = 'reservations/reservation_list.html'
    context_object_name = 'reservations'
    queryset = Reservation.objects.select_related('table', 'client').order_by('-date_debut')


class ReservationCreateView(LoginRequiredMixin, CreateView):
    """Écran 6 : Nouvelle réservation."""
    model = Reservation
    form_class = ReservationForm
    template_name = 'reservations/reservation_create.html'
    success_url = reverse_lazy('salle:table_plan')