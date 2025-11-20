from django.db import models


class Proprietaire(models.Model):
    nom = models.CharField(max_length=120)
    telephone = models.CharField(max_length=40, blank=True)
    courriel = models.EmailField(blank=True)

    def __str__(self):
        return self.nom


from django.db import models

class Patient(models.Model):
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
        if not self.dossier_id:
            self.dossier_id = f"{Patient.objects.count() + 1}"
        super().save(*args, **kwargs)

    def __str__(self):
        label = self.dossier_id or f"ID={self.pk}"
        return f"{self.nom} ({label})"



class Consultation(models.Model):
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

class Prescription(models.Model):
    consultation = models.ForeignKey(
        Consultation, on_delete=models.CASCADE, related_name="prescriptions"
    )
    medicament = models.CharField(max_length=120)
    posologie = models.CharField(max_length=120, help_text="ex. 1 cp 2x/j pendant 7 jours")
    duree = models.CharField(max_length=60, blank=True)       # ex. "7 jours"
    consignes = models.TextField(blank=True)                  # ex. "Donner après le repas"

    def __str__(self):
        return f"{self.medicament} ({self.consultation.patient})"