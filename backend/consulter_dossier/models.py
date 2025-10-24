from django.db import models


class Proprietaire(models.Model):
    nom = models.CharField(max_length=120)
    telephone = models.CharField(max_length=40, blank=True)
    courriel = models.EmailField(blank=True)

    def __str__(self):
        return self.nom


class Patient(models.Model):
    dossier_id = models.CharField(
        max_length=20, unique=True, blank=True,
        help_text="Identifiant unique du dossier (ex. AN-000123). Laisser vide si non utilisé."
    )
    nom = models.CharField(max_length=120)
    espece = models.CharField(max_length=40, help_text="ex. chien, chat, lapin")
    race = models.CharField(max_length=80, blank=True)
    numero_puce = models.CharField(max_length=40, blank=True, help_text="Puce/Tatouage")
    couleur_robe = models.CharField(max_length=60, blank=True)
    date_naissance = models.DateField(null=True, blank=True)
    sexe = models.CharField(max_length=10, blank=True)  # ex. M/F
    sterilise = models.BooleanField(default=False)
    allergies = models.TextField(blank=True)

    proprietaire = models.ForeignKey(
        "Proprietaire", on_delete=models.PROTECT, related_name="patients"
    )

    class Meta:
        indexes = [
            models.Index(fields=["nom"]),
            models.Index(fields=["dossier_id"]),
        ]

    def __str__(self):
        label = self.dossier_id or f"ID={self.pk}"
        return f"{self.nom} ({label})"


class Consultation(models.Model):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="consultations"
    )
    date = models.DateField()
    motif = models.CharField(max_length=200, blank=True)
    anamnese = models.TextField(blank=True)
    examen = models.TextField(blank=True)
    diagnostic = models.TextField(blank=True)
    plan_traitement = models.TextField(blank=True)
    poids_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="ex. 12.50")
    temperature_c = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, help_text="ex. 38.5")

    class Meta:
        ordering = ["-date"]  # les plus récentes d’abord

    def __str__(self):
        return f"Consultation {self.date} - {self.patient}"


class Prescription(models.Model):
    consultation = models.ForeignKey(
        Consultation, on_delete=models.CASCADE, related_name="prescriptions"
    )
    medicament = models.CharField(max_length=120)
    posologie = models.CharField(max_length=120, help_text="ex. 1 comprimé 2x/jour")
    duree = models.CharField(max_length=60, blank=True)  # ex. "7 jours"
    consignes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.medicament} ({self.consultation.patient})"

