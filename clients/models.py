from django.db import models


class Client(models.Model):
    """
    Représente un client du restaurant (fiche client).
    Correspond à la table 'clients' du schéma.
    """
    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prénom")
    email = models.EmailField(unique=True, blank=True, null=True, verbose_name="Email")
    telephone = models.CharField(max_length=20, verbose_name="Téléphone")
    notes = models.TextField(
        blank=True, null=True,
        verbose_name="Notes (préférences, allergies...)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.prenom} {self.nom}"