from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from .serializers import (
    DossierCreateSerializer,
    ProprietaireInSerializer,
    PatientInSerializer,
    ConsultationInSerializer,
    PrescriptionInSerializer,
)
from .models import Patient, Proprietaire, Consultation, Prescription

class CreateDossierView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        ser = DossierCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        if not ser.is_valid():
            return Response({"error": ser.errors}, status=status.HTTP_400_BAD_REQUEST)
        result = ser.save()
        return Response(result, status=status.HTTP_201_CREATED)

# ============================================================================
# AJOUTER TOUT CE QUI SUIT À PARTIR D'ICI
# ============================================================================

class TracableViewMixin:
    """
    Mixin pour gérer automatiquement la traçabilité lors de la création
    et modification d'objets.
    """
    
    def perform_create(self, serializer):
        """Enregistre l'utilisateur créateur lors de la création."""
        serializer.save(
            cree_par=self.request.user,
            modifie_par=self.request.user
        )
    
    def perform_update(self, serializer):
        """Enregistre l'utilisateur modificateur lors de la mise à jour."""
        serializer.save(modifie_par=self.request.user)


class PatientViewSet(TracableViewMixin, ModelViewSet):
    """
    ViewSet pour gérer les patients avec traçabilité.
    
    Fournit automatiquement :
    - GET    /api/patients/           Liste de tous les patients
    - POST   /api/patients/           Créer un nouveau patient
    - GET    /api/patients/{id}/      Détails d'un patient
    - PUT    /api/patients/{id}/      Modifier un patient (complet)
    - PATCH  /api/patients/{id}/      Modifier un patient (partiel)
    - DELETE /api/patients/{id}/      Supprimer un patient
    """
    queryset = Patient.objects.select_related(
        'proprietaire',
        'cree_par',
        'modifie_par'
    ).prefetch_related('consultations')
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """Utilise le bon serializer selon l'action."""
        # Tu peux créer des serializers spécifiques plus tard
        # Pour l'instant, on utilise le serializer de base
        from .serializers import PatientInSerializer
        return PatientInSerializer
    
    @action(detail=True, methods=['get'])
    def historique(self, request, pk=None):
        """
        Récupère l'historique complet d'un patient (traçabilité).
        
        GET /api/patients/{id}/historique/
        """
        patient = self.get_object()
        
        historique = {
            'patient': {
                'id': patient.id,
                'nom': patient.nom,
                'dossier_id': patient.dossier_id,
                'cree_par': {
                    'username': patient.cree_par.username if patient.cree_par else None,
                    'nom_complet': f"{patient.cree_par.first_name} {patient.cree_par.last_name}".strip() if patient.cree_par else None,
                } if patient.cree_par else None,
                'date_creation': patient.date_creation,
                'modifie_par': {
                    'username': patient.modifie_par.username if patient.modifie_par else None,
                    'nom_complet': f"{patient.modifie_par.first_name} {patient.modifie_par.last_name}".strip() if patient.modifie_par else None,
                } if patient.modifie_par else None,
                'date_modification': patient.date_modification,
            },
            'consultations': []
        }
        
        # Ajouter les consultations
        for consultation in patient.consultations.all():
            consult_data = {
                'id': consultation.id,
                'date': consultation.date,
                'motif': consultation.motif,
                'cree_par': {
                    'username': consultation.cree_par.username if consultation.cree_par else None,
                    'nom_complet': f"{consultation.cree_par.first_name} {consultation.cree_par.last_name}".strip() if consultation.cree_par else None,
                } if consultation.cree_par else None,
                'date_creation': consultation.date_creation,
                'prescriptions': []
            }
            
            # Ajouter les prescriptions
            for prescription in consultation.prescriptions.all():
                presc_data = {
                    'medicament': prescription.medicament,
                    'cree_par': {
                        'username': prescription.cree_par.username if prescription.cree_par else None,
                        'nom_complet': f"{prescription.cree_par.first_name} {prescription.cree_par.last_name}".strip() if prescription.cree_par else None,
                    } if prescription.cree_par else None,
                    'date_creation': prescription.date_creation,
                }
                consult_data['prescriptions'].append(presc_data)
            
            historique['consultations'].append(consult_data)
        
        return Response(historique)


class ProprietaireViewSet(TracableViewMixin, ModelViewSet):
    """
    ViewSet pour gérer les propriétaires avec traçabilité.
    
    - GET    /api/proprietaires/
    - POST   /api/proprietaires/
    - GET    /api/proprietaires/{id}/
    - PATCH  /api/proprietaires/{id}/
    - DELETE /api/proprietaires/{id}/
    """
    queryset = Proprietaire.objects.select_related(
        'cree_par',
        'modifie_par'
    ).prefetch_related('patients')
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        from .serializers import ProprietaireInSerializer
        return ProprietaireInSerializer


class ConsultationViewSet(TracableViewMixin, ModelViewSet):
    """
    ViewSet pour gérer les consultations avec traçabilité.
    
    - GET    /api/consultations/
    - POST   /api/consultations/
    - GET    /api/consultations/{id}/
    - PATCH  /api/consultations/{id}/
    - DELETE /api/consultations/{id}/
    """
    queryset = Consultation.objects.select_related(
        'patient',
        'cree_par',
        'modifie_par'
    ).prefetch_related('prescriptions')
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        from .serializers import ConsultationInSerializer
        return ConsultationInSerializer


class PrescriptionViewSet(TracableViewMixin, ModelViewSet):
    """
    ViewSet pour gérer les prescriptions avec traçabilité.
    
    - GET    /api/prescriptions/
    - POST   /api/prescriptions/
    - GET    /api/prescriptions/{id}/
    - PATCH  /api/prescriptions/{id}/
    - DELETE /api/prescriptions/{id}/
    """
    queryset = Prescription.objects.select_related(
        'consultation',
        'consultation__patient',
        'cree_par',
        'modifie_par'
    )
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        from .serializers import PrescriptionInSerializer
        return PrescriptionInSerializer