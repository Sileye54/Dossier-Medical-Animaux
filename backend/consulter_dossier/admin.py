from django.contrib import admin
from .models import Proprietaire, Patient, Consultation, Prescription

class PrescriptionInline(admin.TabularInline):
    model = Prescription
    extra = 0
    fields = ("medicament", "posologie", "duree", "consignes")


class ConsultationInline(admin.TabularInline):
    model = Consultation
    extra = 0
    fields = ("date", "motif", "poids_kg", "temperature_c", "diagnostic", "plan_traitement")
    show_change_link = True  # permet d'ouvrir la consult pour gérer les prescriptions


@admin.register(Proprietaire)
class ProprietaireAdmin(admin.ModelAdmin):
    list_display = ("nom", "telephone", "courriel")
    search_fields = ("nom", "courriel", "telephone")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("id", "dossier_id", "nom", "espece", "proprietaire", "sterilise")
    search_fields = ("dossier_id", "nom", "proprietaire__nom", "numero_puce")
    list_filter = ("espece", "sterilise")
    readonly_fields = ()
    fieldsets = (
        ("Identification", {"fields": ("dossier_id", "nom", "espece", "race", "numero_puce", "couleur_robe")}),
        ("Propriétaire", {"fields": ("proprietaire",)}),
        ("Infos médicales", {"fields": ("date_naissance", "sexe", "sterilise", "allergies")}),
    )
    inlines = [ConsultationInline]


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ("patient", "date", "diagnostic", "poids_kg", "temperature_c")
    search_fields = ("patient__nom", "patient__dossier_id", "diagnostic", "motif")
    list_filter = ("date",)
    inlines = [PrescriptionInline]


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ("consultation", "medicament", "posologie", "duree")
    search_fields = ("medicament", "consultation__patient__nom")
