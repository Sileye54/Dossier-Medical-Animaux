from datetime import date
from django.db.models import Prefetch
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status


from creer_dossier.models import Patient, Consultation
from creer_dossier.serializers import (
    ConsultationInSerializer,
    PrescriptionInSerializer,
)

def _years_between(d1: date | None, d2: date | None) -> int | None:
    if not d1 or not d2:
        return None
    years = d2.year - d1.year - ((d2.month, d2.day) < (d1.month, d1.day))
    return max(0, years)

@api_view(["GET"])
def consulter_dossier(request, ident: str):
    qs = (
        Patient.objects
        .select_related("proprietaire")
        .prefetch_related(
            Prefetch(
                "consultations",
                queryset=Consultation.objects.all()
            )
        )
    )
    patient = qs.filter(dossier_id=ident).first()
    if patient is None:
        try:
            patient = qs.get(pk=int(ident))
        except (ValueError, Patient.DoesNotExist):
            patient = None

    if patient is None:
        return Response({"error": "Dossier introuvable"}, status=status.HTTP_404_NOT_FOUND)

    today = date.today()

    consultations_payload = []
    for c in patient.consultations.all():
        note = c.motif or c.diagnostic or ""
        consultations_payload.append({
            "id": c.id,
            "date": c.date.isoformat() if getattr(c, "date", None) else "",
            "note": note,
        })

    payload = {
        "id": patient.id,
        "nom": patient.nom,
        "espece": patient.espece,
        "age": _years_between(patient.date_naissance, today),
        "sexe": patient.sexe,
        "proprietaire": patient.proprietaire.nom if patient.proprietaire else "",
        "numero_telephone": getattr(patient.proprietaire, "telephone", ""),
        "courriel": getattr(patient.proprietaire, "courriel", ""),
        "consultations": consultations_payload,
    }

    return Response({"dossier": payload}, status=status.HTTP_200_OK)

@api_view(["POST"])
def ajouter_consultation(request):
    ser = ConsultationInSerializer(data=request.data)
    if not ser.is_valid():
        return Response({"error": ser.errors}, status=status.HTTP_400_BAD_REQUEST)

    consultation = ser.save()
    return Response(
        {
            "message": "Consultation ajoutée",
            "consultation": {
                "id": consultation.id,
                "dossier_id": consultation.patient.id,
                "date": consultation.date.isoformat(),
                "note": consultation.motif or consultation.diagnostic or "",
            },
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
def ajouter_prescription(request):
    ser = PrescriptionInSerializer(data=request.data)
    if not ser.is_valid():
        return Response({"error": ser.errors}, status=status.HTTP_400_BAD_REQUEST)

    prescription = ser.save()
    return Response(
        {
            "message": "Prescription ajoutée",
            "prescription": {
                "id": prescription.id,
                "consultation_id": prescription.consultation_id,
                "medicament": prescription.medicament,
                "posologie": prescription.posologie,
                "duree": prescription.duree,
                "consignes": prescription.consignes,
            },
        },
        status=status.HTTP_201_CREATED,
    )
@api_view(["GET"])
def search_dossiers(request):
    """Search patients by dossier_id, PK, patient.nom or proprietaire.nom.

    Query params:
      - q: search term (optional). If absent or empty, returns latest patients.
      - limit: integer max results to return (default 50, max 200).
      - offset: integer offset for pagination (default 0).

    Response: { results: [...], total: N, limit, offset }
    """
    q = request.GET.get("q", "")
    try:
        limit = int(request.GET.get("limit", 50))
    except Exception:
        limit = 50
    try:
        offset = int(request.GET.get("offset", 0))
    except Exception:
        offset = 0

    limit = max(1, min(limit, 200))
    offset = max(0, offset)

    qs = Patient.objects.select_related("proprietaire")

    if q and q.strip():
        q = q.strip()
        filters = Q(dossier_id__iexact=q) | Q(nom__icontains=q) | Q(proprietaire__nom__icontains=q)
        try:
            q_int = int(q)
            filters = filters | Q(pk=q_int)
        except Exception:
            pass

        matches_qs = qs.filter(filters).distinct().order_by("nom")
        total = matches_qs.count()
        matches = matches_qs[offset:offset+limit]
    else:
        matches_qs = qs.order_by("-id")
        total = matches_qs.count()
        matches = matches_qs[offset:offset+limit]

    today = date.today()
    results = []
    for p in matches:
        results.append({
            "id": p.id,
            "dossier_id": p.dossier_id,
            "nom": p.nom,
            "espece": p.espece,
            "age": _years_between(p.date_naissance, today),
            "sexe": p.sexe,
            "proprietaire": p.proprietaire.nom if p.proprietaire else "",
            "numero_telephone": getattr(p.proprietaire, "telephone", ""),
            "courriel": getattr(p.proprietaire, "courriel", ""),
        })

    return Response({"results": results, "total": total, "limit": limit, "offset": offset}, status=status.HTTP_200_OK)

