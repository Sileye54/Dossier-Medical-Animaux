from django.db import models
from django.conf import settings


# ============================================================================
# AJOUTER CE BLOC COMPLET ICI (avant la classe Proprietaire)
# ============================================================================
class TracableModel(models.Model):
    """
    Modèle abstrait pour la traçabilité des actions.
    Tous les modèles qui héritent de cette classe auront automatiquement
    les champs de traçabilité.
    """
    # Utilisateur qui a créé l'enregistrement
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_crees",
        verbose_name="Créé par"
    )
    
    # Date et heure de création
    date_creation = models.DateTimeField(
        auto_now_add=True,
        null=True,
        blank=True,
        verbose_name="Date de création"
    )
    
    # Utilisateur qui a modifié l'enregistrement en dernier
    modifie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_modifies",
        verbose_name="Modifié par"
    )
    
    # Date et heure de dernière modification
    date_modification = models.DateTimeField(
        auto_now=True,
        null=True,
        blank=True,
        verbose_name="Date de modification"
    )
    
    class Meta:
        abstract = True  # Ce modèle ne créera pas de table en base
# ============================================================================


class Proprietaire(TracableModel):
    nom = models.CharField(max_length=120)
    telephone = models.CharField(max_length=40, blank=True)
    courriel = models.EmailField(blank=True)

    def __str__(self):
        return self.nom



class Patient(TracableModel):
    dossier_id = models.CharField(
        max_length=20, unique=True, blank=True,
        help_text="Identifiant unique du dossier (ex. AN-000123)."
    )
    nom = models.CharField(max_length=120)
    espece = models.CharField(max_length=40)
    date_naissance = models.DateField(null=True, blank=True)
    sexe = models.CharField(max_length=10, blank=True)
    proprietaire = models.ForeignKey("Proprietaire", on_delete=models.PROTECT, related_name="patients")

    class Meta:
        indexes = [
            models.Index(fields=["nom"]),
            models.Index(fields=["dossier_id"]),
        ]

    def save(self, *args, **kwargs):
        creating = self.pk is None
        super().save(*args, **kwargs)

        if creating and not self.dossier_id:
            self.dossier_id = f"AN-{self.pk:06d}"
            super().save(update_fields=["dossier_id"])


    def __str__(self):
        label = self.dossier_id or f"ID={self.pk}"
        return f"{self.nom} ({label})"



class Consultation(TracableModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="consultations"
    )
    date = models.DateField()
    motif = models.CharField(max_length=200, blank=True)
    diagnostic = models.TextField(blank=True)

    class Meta:
        ordering = ["-date"]  # plus récentes d’abord

    def __str__(self):
        return f"Consultation {self.date} - {self.patient}"

class Prescription(TracableModel):
    consultation = models.ForeignKey(
        Consultation, on_delete=models.CASCADE, related_name="prescriptions"
    )
    medicament = models.CharField(max_length=120)
    posologie = models.CharField(max_length=120, help_text="ex. 1 cp 2x/j pendant 7 jours")
    duree = models.CharField(max_length=60, blank=True)       # ex. "7 jours"
    notes = models.TextField(blank=True)                      # ex. "Donner après le repas"

    def __str__(self):
        return f"{self.medicament} ({self.consultation.patient})"
