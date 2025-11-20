from django.contrib import admin
from .models import Proprietaire, Patient, Consultation, Prescription


@admin.register(Proprietaire)
class ProprietaireAdmin(admin.ModelAdmin):
    list_display = ("nom", "telephone", "courriel")
    search_fields = ("nom", "telephone", "courriel")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("id", "dossier_id", "nom", "espece", "proprietaire")
    search_fields = ("dossier_id", "nom", "proprietaire__nom")
    list_filter = ("espece",)
    fieldsets = (
        ("Identification", {"fields": ("dossier_id", "nom", "espece")}),
        ("Propriétaire", {"fields": ("proprietaire",)}),
        ("Informations médicales", {"fields": ("date_naissance", "sexe")}),
    )


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ("patient", "date", "motif", "diagnostic")
    search_fields = ("patient__nom", "patient__dossier_id", "motif", "diagnostic")
    list_filter = ("date",)


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ("consultation", "medicament", "posologie", "duree")
    search_fields = ("consultation__patient__nom", "medicament")
    list_filter = ("medicament",)