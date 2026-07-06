from django import forms
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, ListView, DetailView, View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Table, HistoriqueStatutTable, Zone


class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Écran 2 : Tableau de bord.
    Affiche les compteurs par statut, la répartition (donut chart) et l'activité récente.
    """
    template_name = 'salle/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        tables = Table.objects.filter(active=True)

        context['count_libre'] = tables.filter(statut=Table.Statut.LIBRE).count()
        context['count_reservee'] = tables.filter(statut=Table.Statut.RESERVEE).count()
        context['count_occupee'] = tables.filter(statut=Table.Statut.OCCUPEE).count()
        context['count_a_nettoyer'] = tables.filter(statut=Table.Statut.A_NETTOYER).count()
        context['count_hors_service'] = tables.filter(statut=Table.Statut.HORS_SERVICE).count()

        context['activites_recentes'] = HistoriqueStatutTable.objects.select_related(
            'table', 'modifie_par'
        ).order_by('-modifie_a')[:5]

        return context


class TableListView(LoginRequiredMixin, ListView):
    """Écran 4 : Liste des tables."""
    model = Table
    template_name = 'salle/table_list.html'
    context_object_name = 'tables'
    queryset = Table.objects.select_related('zone').filter(active=True).order_by('numero')


class TablePlanView(LoginRequiredMixin, ListView):
    """Écran 3 : Plan visuel des tables, avec filtre par zone."""
    model = Table
    template_name = 'salle/table_plan.html'
    context_object_name = 'tables'

    def get_queryset(self):
        qs = Table.objects.select_related('zone').filter(active=True)
        zone_id = self.request.GET.get('zone')
        if zone_id:
            qs = qs.filter(zone_id=zone_id)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['zones'] = Zone.objects.all()
        context['zone_selectionnee'] = self.request.GET.get('zone', '')
        return context


class TableDetailView(LoginRequiredMixin, DetailView):
    """Écran 5 : Détail d'une table."""
    model = Table
    template_name = 'salle/table_detail.html'
    context_object_name = 'table'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Réservation en cours sur cette table (si occupée)
        context['reservation_active'] = self.object.reservations.filter(
            statut='confirmee'
        ).order_by('-date_debut').first()
        return context


class TableChangeStatusView(LoginRequiredMixin, View):
    """Écran 7 : Formulaire de changement d'état d'une table."""
    template_name = 'salle/table_change_status.html'

    def get(self, request, pk):
        table = get_object_or_404(Table, pk=pk)
        return self._render(request, table)

    def post(self, request, pk):
        table = get_object_or_404(Table, pk=pk)
        nouveau_statut = request.POST.get('statut')
        raison = request.POST.get('raison', '')

        if nouveau_statut in Table.Statut.values:
            ancien_statut = table.statut
            table.statut = nouveau_statut
            table.save()

            # Traçabilité : écriture manuelle ici, sera automatisée par signal à l'étape suivante
            HistoriqueStatutTable.objects.create(
                table=table,
                ancien_statut=ancien_statut,
                nouveau_statut=nouveau_statut,
                modifie_par=request.user,
                raison=raison
            )
            messages.success(request, f"Statut de la table {table.numero} mis à jour.")
            return redirect('salle:table_detail', pk=table.pk)

        messages.error(request, "Statut invalide.")
        return self._render(request, table)

    def _render(self, request, table):
        return render(request, self.template_name, {
            'table': table,
            'statuts': Table.Statut.choices,
        })


class TableHistoryView(LoginRequiredMixin, DetailView):
    """Écran 10 : Historique d'une table."""
    model = Table
    template_name = 'salle/table_history.html'
    context_object_name = 'table'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['historique'] = self.object.historique.select_related('modifie_par').all()
        return context


class CleaningListView(LoginRequiredMixin, ListView):
    """Écran 8 : Tables à nettoyer."""
    model = Table
    template_name = 'salle/cleaning_list.html'
    context_object_name = 'tables'
    queryset = Table.objects.select_related('zone').filter(
        statut=Table.Statut.A_NETTOYER, active=True
    )


class OutOfServiceListView(LoginRequiredMixin, ListView):
    """Écran 9 : Tables hors service."""
    model = Table
    template_name = 'salle/out_of_service_list.html'
    context_object_name = 'tables'
    queryset = Table.objects.select_related('zone').filter(
        statut=Table.Statut.HORS_SERVICE, active=True
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tables_disponibles'] = Table.objects.filter(active=True).exclude(
            statut=Table.Statut.HORS_SERVICE
        )
        return context


class MarkTableCleanView(LoginRequiredMixin, View):
    """Action rapide (écran 8) : passe une table de 'à nettoyer' à 'libre' en un clic."""

    def post(self, request, pk):
        table = get_object_or_404(Table, pk=pk)
        ancien_statut = table.statut
        table.statut = Table.Statut.LIBRE
        table.save()

        HistoriqueStatutTable.objects.create(
            table=table,
            ancien_statut=ancien_statut,
            nouveau_statut=Table.Statut.LIBRE,
            modifie_par=request.user,
            raison="Nettoyage terminé"
        )
        messages.success(request, f"Table {table.numero} marquée comme propre.")
        return redirect('salle:cleaning_list')


class AddOutOfServiceView(LoginRequiredMixin, View):
    """Écran 9 : ajouter une table à la liste 'hors service' avec une raison."""
    template_name = 'salle/add_out_of_service.html'

    def get(self, request):
        tables_disponibles = Table.objects.filter(active=True).exclude(
            statut=Table.Statut.HORS_SERVICE
        )
        return render(request, self.template_name, {'tables': tables_disponibles})

    def post(self, request):
        table_id = request.POST.get('table')
        raison = request.POST.get('raison', '')
        table = get_object_or_404(Table, pk=table_id)

        ancien_statut = table.statut
        table.statut = Table.Statut.HORS_SERVICE
        table.save()

        HistoriqueStatutTable.objects.create(
            table=table,
            ancien_statut=ancien_statut,
            nouveau_statut=Table.Statut.HORS_SERVICE,
            modifie_par=request.user,
            raison=raison
        )
        messages.success(request, f"Table {table.numero} mise hors service.")
        return redirect('salle:out_of_service_list')


class TableForm(forms.ModelForm):
    """Formulaire de création/édition d'une table, stylé comme le reste de l'app."""

    class Meta:
        model = Table
        fields = ['zone', 'numero', 'capacite', 'forme', 'position_x', 'position_y', 'active']
        widgets = {
            'zone': forms.Select(attrs={'class': 'form-input'}),
            'numero': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Ex: T1, S3, V2'}),
            'capacite': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
            'forme': forms.Select(attrs={'class': 'form-input'}),
            'position_x': forms.NumberInput(attrs={'class': 'form-input', 'min': 0, 'max': 100, 'step': '0.01'}),
            'position_y': forms.NumberInput(attrs={'class': 'form-input', 'min': 0, 'max': 100, 'step': '0.01'}),
        }


class TableCreateView(LoginRequiredMixin, CreateView):
    """Formulaire d'ajout d'une nouvelle table (bouton de l'écran 4)."""
    model = Table
    form_class = TableForm
    template_name = 'salle/table_form.html'
    success_url = reverse_lazy('salle:table_list')