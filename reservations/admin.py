from django.contrib import admin
from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = [
        'nom_client', 'table', 'date_debut', 'date_fin',
        'nombre_personnes', 'statut'
    ]
    list_filter = ['statut', 'table__zone', 'date_debut']
    search_fields = ['nom_client', 'telephone_client']
    date_hierarchy = 'date_debut'  # ajoute une navigation par date en haut de la liste