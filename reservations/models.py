from django.db import models
from salle.models import Table
from clients.models import Client


class Reservation(models.Model):
    """
    Représente une réservation d'une table par un client.
    Correspond à la table 'reservations' du schéma.
    """

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        CONFIRMEE = 'confirmee', 'Confirmée'
        TERMINEE = 'terminee', 'Terminée'
        ANNULEE = 'annulee', 'Annulée'
        NON_VENUE = 'non_venue', 'Non venue'

    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name="Table"
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='reservations',
        verbose_name="Client (si compte existant)"
    )
    nom_client = models.CharField(
        max_length=150, verbose_name="Nom du client (si pas de compte)"
    )
    telephone_client = models.CharField(max_length=20, verbose_name="Téléphone")
    nombre_personnes = models.PositiveIntegerField(verbose_name="Nombre de personnes")
    date_debut = models.DateTimeField(verbose_name="Heure de réservation")
    date_fin = models.DateTimeField(verbose_name="Heure de fin estimée")
    statut = models.CharField(
        max_length=20,
        choices=Statut.choices,
        default=Statut.EN_ATTENTE,
        verbose_name="Statut"
    )
    notes = models.TextField(
        blank=True, null=True,
        verbose_name="Notes (ex: anniversaire, chaise haute...)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"
        ordering = ['date_debut']

    def __str__(self):
        return f"{self.nom_client} - {self.table} - {self.date_debut:%d/%m/%Y %H:%M}"