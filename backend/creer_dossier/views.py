from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from django.http import HttpResponse
from .pdf_generator import DossierPDFGenerator
from .serializers import (
    DossierCreateSerializer,
    ProprietaireInSerializer,
    PatientInSerializer,
    ConsultationInSerializer,
    PrescriptionInSerializer,
)
from .models import Patient, Proprietaire, Consultation, Prescription

# django-filter est optionnel : degrade proprement si non installé
try:
    import django_filters as df
    from django_filters import rest_framework as filters
except ImportError:  # pragma: no cover
    df = None
    filters = None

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
    
    # AJOUTER CETTE MÉTHODE POUR GÉRER LES PERMISSIONS DE SUPPRESSION
    def get_permissions(self):
        """
        Surcharge pour appliquer des permissions spécifiques à la suppression.
        """
        if self.action == 'destroy':
            # Pour la suppression, seuls ADMIN et VETO peuvent
            # On utilise IsAuthenticated par défaut, vérification supplémentaire dans la méthode
            return [IsAuthenticated()]
        return [IsAuthenticated()]
    
    def get_serializer_class(self):
        """Utilise le bon serializer selon l'action."""
        from .serializers import PatientInSerializer
        return PatientInSerializer
    
    def destroy(self, request, *args, **kwargs):
        """
        Suppression d'un dossier médical.
        Seuls ADMIN et VETO peuvent supprimer des dossiers.
        """
        patient = self.get_object()
        
        # Récupérer les rôles de l'utilisateur via la relation ManyToMany
        # Votre modèle utilise user.roles.all() pour accéder aux rôles
        user_role_codes = list(request.user.roles.values_list('code', flat=True))
        
        print(f"DEBUG - Username: {request.user.username}")
        print(f"DEBUG - Rôles utilisateur: {user_role_codes}")
        
        # Vérifier si l'utilisateur a au moins un des rôles requis
        # Les superutilisateurs peuvent aussi supprimer
        if request.user.is_superuser:
            has_permission = True
            user_role_codes = ["SUPERUSER"] + user_role_codes
        else:
            has_permission = any(role in ['ADMIN', 'VETO'] for role in user_role_codes)
        
        if not has_permission:
            return Response(
                {
                    "detail": "Vous n'avez pas la permission de supprimer un dossier médical.",
                    "code": "permission_denied",
                    "role_requis": ["ADMIN", "VETO"],
                    "votre_roles": user_role_codes,
                    "username": request.user.username,
                    "is_superuser": request.user.is_superuser
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            # Récupérer l'ID du dossier avant suppression pour le message
            dossier_id = patient.dossier_id
            patient_id = patient.id
            
            # Supprimer le patient (cela supprimera aussi consultations et prescriptions via CASCADE)
            patient.delete()
            
            # Log de l'action
            print(f"[SUPPRESSION] Utilisateur {request.user.username} (rôles: {user_role_codes}) a supprimé le dossier {dossier_id}")
            
            return Response(
                {
                    "success": True,
                    "message": f"Dossier {dossier_id} supprimé avec succès.",
                    "dossier_id": dossier_id,
                    "patient_id": patient_id,
                    "supprime_par": {
                        "id": request.user.id,
                        "username": request.user.username,
                        "roles": user_role_codes
                    }
                },
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            print(f"Erreur suppression dossier: {e}")
            return Response(
                {
                    "detail": f"Erreur lors de la suppression du dossier: {str(e)}",
                    "code": "suppression_error"
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def soft_delete(self, request, pk=None):
        """
        Soft delete - Marquer comme inactif sans suppression physique.
        Alternative à la suppression définitive.
        """
        patient = self.get_object()
        
        # Vérifier les permissions
        user_role_codes = list(request.user.roles.values_list('code', flat=True))
        has_permission = any(role in ['ADMIN', 'VETO'] for role in user_role_codes)
        
        if not has_permission and not request.user.is_superuser:
            return Response(
                {
                    "detail": "Permission refusée.",
                    "code": "permission_denied",
                    "votre_roles": user_role_codes
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Ajouter un champ 'is_active' dans le modèle si vous voulez cette fonctionnalité
        # Pour l'instant, on retourne une info que cette fonctionnalité n'est pas implémentée
        return Response(
            {
                "detail": "Le soft delete n'est pas implémenté. Utilisez DELETE pour supprimer définitivement.",
                "info": "Pour implémenter le soft delete, ajoutez un champ 'is_active' dans le modèle Patient."
            },
            status=status.HTTP_501_NOT_IMPLEMENTED
        )
    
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

if df:
    class DossierFilter(df.FilterSet):
        """Filtres avancés pour les dossiers (nécessite django-filter)."""
        nom = df.CharFilter(lookup_expr='icontains')
        dossier_id = df.CharFilter(lookup_expr='icontains')
        espece = df.CharFilter(lookup_expr='iexact')
        sexe = df.CharFilter(lookup_expr='iexact')
        date_naissance_min = df.DateFilter(field_name='date_naissance', lookup_expr='gte')
        date_naissance_max = df.DateFilter(field_name='date_naissance', lookup_expr='lte')
        proprietaire_nom = df.CharFilter(field_name='proprietaire__nom', lookup_expr='icontains')
        proprietaire_telephone = df.CharFilter(field_name='proprietaire__telephone', lookup_expr='icontains')
        
        # Recherche combinée
        recherche = df.CharFilter(method='filter_recherche')
        
        # Tri
        ordering = filters.OrderingFilter(
            fields=(
                ('nom', 'nom'),
                ('dossier_id', 'dossier_id'),
                ('date_naissance', 'date_naissance'),
                ('date_creation', 'date_creation'),
            )
        )
        
        def filter_recherche(self, queryset, name, value):
            """Recherche globale dans plusieurs champs"""
            from django.db.models import Q
            return queryset.filter(
                Q(nom__icontains=value) |
                Q(dossier_id__icontains=value) |
                Q(proprietaire__nom__icontains=value) |
                Q(proprietaire__telephone__icontains=value)
            ).distinct()
        
        class Meta:
            model = Patient
            fields = []
else:
    DossierFilter = None


class DossierAvanceViewSet(ModelViewSet):
    """ViewSet pour la recherche avancée"""
    queryset = Patient.objects.select_related(
        'proprietaire',
        'cree_par',
        'modifie_par'
    ).prefetch_related('consultations', 'consultations__prescriptions')
    
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.DjangoFilterBackend] if filters else []
    filterset_class = DossierFilter
    
    def get_queryset(self):
        """
        Si django-filter n'est pas installé, applique quelques filtres simples
        manuellement pour éviter l'erreur d'import.
        """
        qs = super().get_queryset()
        if filters:
            return qs

        params = self.request.query_params
        nom = params.get('nom', '').strip()
        dossier_id = params.get('dossier_id', '').strip()
        espece = params.get('espece', '').strip()
        sexe = params.get('sexe', '').strip()
        proprietaire_nom = params.get('proprietaire_nom', '').strip()
        proprietaire_telephone = params.get('proprietaire_telephone', '').strip()
        recherche = params.get('recherche', '').strip()
        date_naissance_min = params.get('date_naissance_min', '').strip()
        date_naissance_max = params.get('date_naissance_max', '').strip()

        if nom:
            qs = qs.filter(nom__icontains=nom)
        if dossier_id:
            qs = qs.filter(dossier_id__icontains=dossier_id)
        if espece:
            qs = qs.filter(espece__iexact=espece)
        if sexe:
            qs = qs.filter(sexe__iexact=sexe)
        if proprietaire_nom:
            qs = qs.filter(proprietaire__nom__icontains=proprietaire_nom)
        if proprietaire_telephone:
            qs = qs.filter(proprietaire__telephone__icontains=proprietaire_telephone)
        if date_naissance_min:
            qs = qs.filter(date_naissance__gte=date_naissance_min)
        if date_naissance_max:
            qs = qs.filter(date_naissance__lte=date_naissance_max)
        if recherche:
            from django.db.models import Q
            qs = qs.filter(
                Q(nom__icontains=recherche) |
                Q(dossier_id__icontains=recherche) |
                Q(proprietaire__nom__icontains=recherche) |
                Q(proprietaire__telephone__icontains=recherche)
            ).distinct()
        return qs

    def get_serializer_class(self):
        # Tu dois créer ce serializer ou utiliser un existant
        from .serializers import PatientDetailSerializer
        return PatientDetailSerializer
    
    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        """Statistiques sur les dossiers"""
        from django.db.models import Count
        from django.utils import timezone
        from datetime import timedelta
        
        total = self.queryset.count()
        
        # Par espèce
        par_espece = self.queryset.values('espece').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Par sexe
        par_sexe = self.queryset.values('sexe').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Nouveaux (dernier mois)
        un_mois = timezone.now() - timedelta(days=30)
        nouveaux = self.queryset.filter(
            date_creation__gte=un_mois
        ).count()
        
        return Response({
            'total': total,
            'par_espece': list(par_espece),
            'par_sexe': list(par_sexe),
            'nouveaux_dernier_mois': nouveaux,
        })
    
# ============================================================================
# AJOUTER CETTE FONCTION À LA FIN DU FICHIER views.py (avant les imports circulaires)
# ============================================================================

from rest_framework.decorators import api_view, permission_classes
from django.db.models import Q

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def recherche_avancee(request):
    """
    Recherche avancée avec filtres multiples
    GET /api/recherche-avancee/?nom=rex&espece=Chien&proprietaire_nom=Dupont
    """
    # Récupérer les paramètres de recherche
    nom = request.query_params.get('nom', '')
    dossier_id = request.query_params.get('dossier_id', '')
    espece = request.query_params.get('espece', '')
    sexe = request.query_params.get('sexe', '')
    proprietaire_nom = request.query_params.get('proprietaire_nom', '')
    proprietaire_telephone = request.query_params.get('proprietaire_telephone', '')
    recherche = request.query_params.get('recherche', '')
    date_naissance_min = request.query_params.get('date_naissance_min', '')
    date_naissance_max = request.query_params.get('date_naissance_max', '')
    
    # Construire le queryset de base
    queryset = Patient.objects.select_related(
        'proprietaire',
        'cree_par',
        'modifie_par'
    ).prefetch_related('consultations', 'consultations__prescriptions')
    
    # Appliquer les filtres individuels
    if nom:
        queryset = queryset.filter(nom__icontains=nom)
    
    if dossier_id:
        queryset = queryset.filter(dossier_id__icontains=dossier_id)
    
    if espece:
        queryset = queryset.filter(espece__iexact=espece)
    
    if sexe:
        queryset = queryset.filter(sexe__iexact=sexe)
    
    if proprietaire_nom:
        queryset = queryset.filter(proprietaire__nom__icontains=proprietaire_nom)
    
    if proprietaire_telephone:
        queryset = queryset.filter(proprietaire__telephone__icontains=proprietaire_telephone)
    
    # Filtres par date
    if date_naissance_min:
        queryset = queryset.filter(date_naissance__gte=date_naissance_min)
    
    if date_naissance_max:
        queryset = queryset.filter(date_naissance__lte=date_naissance_max)
    
    # Recherche globale (prioritaire si fournie)
    if recherche:
        queryset = queryset.filter(
            Q(nom__icontains=recherche) |
            Q(dossier_id__icontains=recherche) |
            Q(proprietaire__nom__icontains=recherche) |
            Q(proprietaire__telephone__icontains=recherche)
        ).distinct()
    
    # Tri
    ordering = request.query_params.get('ordering', '-date_creation')
    if ordering:
        queryset = queryset.order_by(ordering)
    
    # Pagination
    try:
        page = int(request.query_params.get('page', 1))
        page_size = min(int(request.query_params.get('page_size', 20)), 100)  # Limite à 100 max
    except ValueError:
        page = 1
        page_size = 20
    
    start = (page - 1) * page_size
    end = start + page_size
    
    total = queryset.count()
    patients = queryset[start:end]
    
    # Utiliser le serializer existant
    from .serializers import PatientInSerializer
    serializer = PatientInSerializer(patients, many=True)
    
    # Construire les URLs de pagination
    base_url = request.build_absolute_uri('/api/recherche-avancee/')
    query_dict = request.GET.copy()
    
    next_url = None
    if end < total:
        query_dict['page'] = str(page + 1)
        next_url = f"{base_url}?{query_dict.urlencode()}"
    
    previous_url = None
    if start > 0:
        query_dict['page'] = str(page - 1)
        previous_url = f"{base_url}?{query_dict.urlencode()}"
    
    return Response({
        'results': serializer.data,
        'count': total,
        'page': page,
        'page_size': page_size,
        'next': next_url,
        'previous': previous_url,
        'filters_applied': {
            'nom': nom,
            'dossier_id': dossier_id,
            'espece': espece,
            'sexe': sexe,
            'proprietaire_nom': proprietaire_nom,
            'recherche': recherche,
        }
    })

class GenerateDossierPDFView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, identifier=None, identifier_type='dossier'):
        try:
            from .pdf_generator import DossierPDFGenerator  # import tardif pour éviter l'échec si reportlab absent
        except ImportError:
            return Response(
                {"error": "Génération PDF indisponible : dépendance 'reportlab' manquante."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        try:
            if identifier_type == 'dossier':
                patient = Patient.objects.select_related('proprietaire').prefetch_related(
                    'consultations__prescriptions',
                    'consultations__cree_par',
                    'consultations__modifie_par'
                ).get(dossier_id=identifier)
            else: 
                patient = Patient.objects.select_related('proprietaire').prefetch_related(
                    'consultations__prescriptions',
                    'consultations__cree_par',
                    'consultations__modifie_par'
                ).get(id=identifier)
            
            generator = DossierPDFGenerator(patient)
            pdf_buffer = generator.generate()
            filename = generator.get_filename()
            
            response = HttpResponse(pdf_buffer, content_type='application/pdf')
            response['Content-Disposition'] = 'attachment; filename="{}"'.format(filename)
            
            return response
            
        except Patient.DoesNotExist:
            return Response(
                {"error": "{} avec {} '{}' introuvable".format(
                    "Patient",
                    identifier_type,
                    identifier
                )},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": "Erreur lors de la generation du PDF: {}".format(str(e))},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
