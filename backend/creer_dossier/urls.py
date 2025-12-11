from django.urls import path, include 
from rest_framework.routers import DefaultRouter 
from .views import (  
    CreateDossierView,
    PatientViewSet,         # ← AJOUTER
    ProprietaireViewSet,    # ← AJOUTER
    ConsultationViewSet,    # ← AJOUTER
    PrescriptionViewSet,    # ← AJOUTER
    GenerateDossierPDFView,
    recherche_avancee,      # ← AJOUTER
)

# ============================================================================
# AJOUTER CE BLOC COMPLET ICI (Configuration du routeur)
# ============================================================================
# Configuration du routeur pour les ViewSets
router = DefaultRouter()
router.register(r'patients', PatientViewSet, basename='patient')
router.register(r'proprietaires', ProprietaireViewSet, basename='proprietaire')
router.register(r'consultations', ConsultationViewSet, basename='consultation')
router.register(r'prescriptions', PrescriptionViewSet, basename='prescription')
# ============================================================================


urlpatterns = [
    path("dossier/", CreateDossierView.as_view(), name="creer-dossier"),
    path('recherche-avancee/', recherche_avancee, name='recherche-avancee'),
    path('dossiers/<str:identifier>/pdf/', 
         GenerateDossierPDFView.as_view(), 
         {'identifier_type': 'dossier'}, 
         name='generate-dossier-pdf'),
    
    path('patients/<int:identifier>/pdf/', 
         GenerateDossierPDFView.as_view(), 
         {'identifier_type': 'patient'}, 
         name='generate-patient-pdf'),
    path('', include(router.urls)),
]
