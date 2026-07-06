from django.db import models
from django.conf import settings


class Zone(models.Model):
    """
    Représente une zone du restaurant (Terrasse, Salle Principale, VIP...).
    Correspond à la table 'zones' du schéma.
    """
    nom = models.CharField(max_length=100, verbose_name="Nom de la zone")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Zone"
        verbose_name_plural = "Zones"
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Table(models.Model):
    """
    Représente une table physique du restaurant.
    Correspond à la table 'tables' du schéma.
    """

    class Forme(models.TextChoices):
        ROND = 'rond', 'Rond'
        CARRE = 'carre', 'Carré'
        RECTANGLE = 'rectangle', 'Rectangle'
        OVALE = 'ovale', 'Ovale'

    class Statut(models.TextChoices):
        LIBRE = 'libre', 'Libre'
        RESERVEE = 'reservee', 'Réservée'
        OCCUPEE = 'occupee', 'Occupée'
        A_NETTOYER = 'a_nettoyer', 'À nettoyer'
        HORS_SERVICE = 'hors_service', 'Hors service'

    zone = models.ForeignKey(
        Zone,
        on_delete=models.PROTECT,
        related_name='tables',
        verbose_name="Zone"
    )
    numero = models.CharField(max_length=10, verbose_name="Numéro de table")
    capacite = models.PositiveIntegerField(verbose_name="Capacité (nombre de places)")
    forme = models.CharField(
        max_length=20,
        choices=Forme.choices,
        default=Forme.ROND,
        verbose_name="Forme"
    )
    position_x = models.DecimalField(
        max_digits=5, decimal_places=2,
        verbose_name="Position X (%)"
    )
    position_y = models.DecimalField(
        max_digits=5, decimal_places=2,
        verbose_name="Position Y (%)"
    )
    statut = models.CharField(
        max_length=20,
        choices=Statut.choices,
        default=Statut.LIBRE,
        verbose_name="Statut"
    )
    active = models.BooleanField(default=True, verbose_name="Visible sur le plan")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Table"
        verbose_name_plural = "Tables"
        ordering = ['zone', 'numero']
        unique_together = ['zone', 'numero']  # pas 2 tables identiques dans la même zone

    def __str__(self):
        return f"{self.numero} ({self.zone.nom})"


class HistoriqueStatutTable(models.Model):
    """
    Trace chaque changement de statut d'une table (audit trail).
    Correspond à la table 'historique_statuts_tables' du schéma.
    """
    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE,
        related_name='historique',
        verbose_name="Table"
    )
    ancien_statut = models.CharField(max_length=20, verbose_name="Ancien statut")
    nouveau_statut = models.CharField(max_length=20, verbose_name="Nouveau statut")
    modifie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='changements_statut',
        verbose_name="Modifié par"
    )
    modifie_a = models.DateTimeField(auto_now_add=True, verbose_name="Date du changement")
    raison = models.TextField(blank=True, null=True, verbose_name="Raison")

    class Meta:
        verbose_name = "Historique de statut"
        verbose_name_plural = "Historiques de statuts"
        ordering = ['-modifie_a']

    def __str__(self):
        return f"{self.table} : {self.ancien_statut} → {self.nouveau_statut}"