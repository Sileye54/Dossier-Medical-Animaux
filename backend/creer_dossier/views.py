from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.http import HttpResponse
from .pdf_generator import DossierPDFGenerator
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.decorators import api_view, permission_classes
from django.db.models import Q

from .serializers import (
    DossierCreateSerializer,
    ProprietaireInSerializer,
    PatientInSerializer,
    ConsultationInSerializer,
    PrescriptionInSerializer,
)
from .models import Patient, Proprietaire, Consultation, Prescription

try:
    import django_filters as df
    from django_filters import rest_framework as filters
except ImportError: 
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


class TracableViewMixin:
    def perform_create(self, serializer):
        serializer.save(
            cree_par=self.request.user,
            modifie_par=self.request.user
        )
    
    def perform_update(self, serializer):
        serializer.save(modifie_par=self.request.user)


class PatientViewSet(TracableViewMixin, ModelViewSet):
    queryset = Patient.objects.select_related(
        'proprietaire',
        'cree_par',
        'modifie_par'
    ).prefetch_related('consultations')
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        from .serializers import PatientInSerializer
        return PatientInSerializer
    
    @action(detail=True, methods=['get'])
    def historique(self, request, pk=None):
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
    queryset = Proprietaire.objects.select_related(
        'cree_par',
        'modifie_par'
    ).prefetch_related('patients')
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        from .serializers import ProprietaireInSerializer
        return ProprietaireInSerializer


class ConsultationViewSet(TracableViewMixin, ModelViewSet):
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
        nom = df.CharFilter(lookup_expr='icontains')
        dossier_id = df.CharFilter(lookup_expr='icontains')
        espece = df.CharFilter(lookup_expr='iexact')
        sexe = df.CharFilter(lookup_expr='iexact')
        date_naissance_min = df.DateFilter(field_name='date_naissance', lookup_expr='gte')
        date_naissance_max = df.DateFilter(field_name='date_naissance', lookup_expr='lte')
        proprietaire_nom = df.CharFilter(field_name='proprietaire__nom', lookup_expr='icontains')
        proprietaire_telephone = df.CharFilter(field_name='proprietaire__telephone', lookup_expr='icontains')
       
        recherche = df.CharFilter(method='filter_recherche')
        
        ordering = filters.OrderingFilter(
            fields=(
                ('nom', 'nom'),
                ('dossier_id', 'dossier_id'),
                ('date_naissance', 'date_naissance'),
                ('date_creation', 'date_creation'),
            )
        )
        
        def filter_recherche(self, queryset, name, value):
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
    queryset = Patient.objects.select_related(
        'proprietaire',
        'cree_par',
        'modifie_par'
    ).prefetch_related('consultations', 'consultations__prescriptions')
    
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.DjangoFilterBackend] if filters else []
    filterset_class = DossierFilter
    
    def get_queryset(self):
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
        from .serializers import PatientDetailSerializer
        return PatientDetailSerializer
    
    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        from django.db.models import Count
        from django.utils import timezone
        from datetime import timedelta
        
        total = self.queryset.count()
        
        par_espece = self.queryset.values('espece').annotate(
            count=Count('id')
        ).order_by('-count')
        
        par_sexe = self.queryset.values('sexe').annotate(
            count=Count('id')
        ).order_by('-count')
        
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
    


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def recherche_avancee(request):
    nom = request.query_params.get('nom', '')
    dossier_id = request.query_params.get('dossier_id', '')
    espece = request.query_params.get('espece', '')
    sexe = request.query_params.get('sexe', '')
    proprietaire_nom = request.query_params.get('proprietaire_nom', '')
    proprietaire_telephone = request.query_params.get('proprietaire_telephone', '')
    recherche = request.query_params.get('recherche', '')
    date_naissance_min = request.query_params.get('date_naissance_min', '')
    date_naissance_max = request.query_params.get('date_naissance_max', '')
    
    queryset = Patient.objects.select_related(
        'proprietaire',
        'cree_par',
        'modifie_par'
    ).prefetch_related('consultations', 'consultations__prescriptions')
    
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
    
    if date_naissance_min:
        queryset = queryset.filter(date_naissance__gte=date_naissance_min)
    
    if date_naissance_max:
        queryset = queryset.filter(date_naissance__lte=date_naissance_max)
    
    if recherche:
        queryset = queryset.filter(
            Q(nom__icontains=recherche) |
            Q(dossier_id__icontains=recherche) |
            Q(proprietaire__nom__icontains=recherche) |
            Q(proprietaire__telephone__icontains=recherche)
        ).distinct()
    
    ordering = request.query_params.get('ordering', '-date_creation')
    if ordering:
        queryset = queryset.order_by(ordering)
    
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
    
    from .serializers import PatientInSerializer
    serializer = PatientInSerializer(patients, many=True)
    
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