from django.contrib import admin
from .models import Zone, Table, HistoriqueStatutTable
from django.contrib import admin

admin.site.site_header = "Gestion des Tables - Administration"
admin.site.site_title = "Gestion des Tables"
admin.site.index_title = "Tableau de bord administrateur"


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ['nom', 'description', 'created_at']
    search_fields = ['nom']


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ['numero', 'zone', 'capacite', 'forme', 'statut', 'active']
    list_filter = ['zone', 'statut', 'forme', 'active']
    search_fields = ['numero']
    list_editable = ['statut']  # permet de changer le statut directement depuis la liste


@admin.register(HistoriqueStatutTable)
class HistoriqueStatutTableAdmin(admin.ModelAdmin):
    list_display = ['table', 'ancien_statut', 'nouveau_statut', 'modifie_par', 'modifie_a']
    list_filter = ['table__zone', 'modifie_a']
    readonly_fields = ['modifie_a']  # l'historique ne doit jamais être modifié manuellement