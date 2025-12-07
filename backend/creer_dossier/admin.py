from django.contrib import admin
from django.utils.html import format_html
from .models import Proprietaire, Patient, Consultation, Prescription


class TracabiliteAdminMixin:
    """
    Mixin pour afficher les informations de traçabilité dans l'admin Django.
    """
    
    def afficher_cree_par(self, obj):
        """Affiche l'utilisateur qui a créé l'objet avec une couleur."""
        if obj.cree_par:
            return format_html(
                '<span style="color: green; font-weight: bold;">{}</span>',
                obj.cree_par.username
            )
        return '-'
    afficher_cree_par.short_description = 'Créé par'
    
    def afficher_modifie_par(self, obj):
        """Affiche l'utilisateur qui a modifié l'objet en dernier avec une couleur."""
        if obj.modifie_par:
            return format_html(
                '<span style="color: blue; font-weight: bold;">{}</span>',
                obj.modifie_par.username
            )
        return '-'
    afficher_modifie_par.short_description = 'Modifié par'


@admin.register(Proprietaire)
class ProprietaireAdmin(TracabiliteAdminMixin, admin.ModelAdmin):
    list_display = ("nom", "telephone", "courriel", "afficher_cree_par", "date_creation")
    search_fields = ("nom", "telephone", "courriel")
    list_filter = ("date_creation", "cree_par")
    
    readonly_fields = ("cree_par", "date_creation", "modifie_par", "date_modification")
    
    fieldsets = (
        ("Informations du propriétaire", {
            "fields": ("nom", "telephone", "courriel")
        }),
        ("Traçabilité", {
            "fields": (
                ("cree_par", "date_creation"),
                ("modifie_par", "date_modification")
            ),
            "classes": ("collapse",)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.cree_par = request.user
        obj.modifie_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(Patient)
class PatientAdmin(TracabiliteAdminMixin, admin.ModelAdmin):
    list_display = ("id", "dossier_id", "nom", "espece", "proprietaire", "afficher_cree_par", "date_creation")
    search_fields = ("dossier_id", "nom", "proprietaire__nom")
    list_filter = ("espece", "date_creation", "cree_par")
    
    readonly_fields = ("dossier_id", "cree_par", "date_creation", "modifie_par", "date_modification")
    
    fieldsets = (
        ("Identification", {"fields": ("dossier_id", "nom", "espece")}),
        ("Propriétaire", {"fields": ("proprietaire",)}),
        ("Informations médicales", {"fields": ("date_naissance", "sexe")}),
        ("Traçabilité", {
            "fields": (
                ("cree_par", "date_creation"),
                ("modifie_par", "date_modification")
            ),
            "classes": ("collapse",)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.cree_par = request.user
        obj.modifie_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(Consultation)
class ConsultationAdmin(TracabiliteAdminMixin, admin.ModelAdmin):
    list_display = ("patient", "date", "motif", "diagnostic", "afficher_cree_par", "date_creation")
    search_fields = ("patient__nom", "patient__dossier_id", "motif", "diagnostic")
    list_filter = ("date", "date_creation", "cree_par")
    
    readonly_fields = ("cree_par", "date_creation", "modifie_par", "date_modification")
    
    fieldsets = (
        ("Informations de la consultation", {
            "fields": ("patient", "date", "motif", "diagnostic")
        }),
        ("Traçabilité", {
            "fields": (
                ("cree_par", "date_creation"),
                ("modifie_par", "date_modification")
            ),
            "classes": ("collapse",)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.cree_par = request.user
        obj.modifie_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(Prescription)
class PrescriptionAdmin(TracabiliteAdminMixin, admin.ModelAdmin):
    list_display = ("consultation", "medicament", "posologie", "duree", "afficher_cree_par", "date_creation")
    search_fields = ("consultation__patient__nom", "medicament")
    list_filter = ("medicament", "date_creation", "cree_par")
    
    readonly_fields = ("cree_par", "date_creation", "modifie_par", "date_modification")
    
    fieldsets = (
        ("Informations de la prescription", {
            "fields": ("consultation", "medicament", "posologie", "duree", "notes")
        }),
        ("Traçabilité", {
            "fields": (
                ("cree_par", "date_creation"),
                ("modifie_par", "date_modification")
            ),
            "classes": ("collapse",)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.cree_par = request.user
        obj.modifie_par = request.user
        super().save_model(request, obj, form, change)