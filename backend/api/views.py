from datetime import date
from django.db.models import Prefetch, Q
from django.contrib.auth import get_user_model 

from rest_framework.decorators import api_view, permission_classes  
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAdminUser  

from creer_dossier.models import Patient, Consultation, Prescription, Proprietaire
from creer_dossier.serializers import (
    ConsultationInSerializer,
    PrescriptionInSerializer,
)

User = get_user_model()


def _years_between(d1: date | None, d2: date | None) -> int | None:
    if not d1 or not d2:
        return None
    try:
        if isinstance(d1, str):
            d1 = date.fromisoformat(d1)
    except Exception:
        return None
    try:
        if isinstance(d2, str):
            d2 = date.fromisoformat(d2)
    except Exception:
        return None

    try:
        years = d2.year - d1.year - ((d2.month, d2.day) < (d1.month, d1.day))
    except Exception:
        return None
    return max(0, years)


@api_view(["GET", "PUT", "PATCH"])
def consulter_dossier(request, ident: str):
    qs = (
        Patient.objects
        .select_related("proprietaire")
        .prefetch_related(
            Prefetch(
                "consultations",
                queryset=Consultation.objects.prefetch_related("prescriptions").all()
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

    if request.method in ("PUT", "PATCH"):
        data = request.data
        updated = False
        for f in ("nom", "espece", "date_naissance", "sexe"):
            if f in data:
                setattr(patient, f, data.get(f))
                updated = True

        prop = data.get("proprietaire")
        if isinstance(prop, dict):
            owner = patient.proprietaire
            if owner:
                if "nom" in prop:
                    owner.nom = prop.get("nom")
                if "telephone" in prop:
                    owner.telephone = prop.get("telephone")
                if "courriel" in prop:
                    owner.courriel = prop.get("courriel")
                owner.save()
            else:
                owner = Proprietaire.objects.create(
                    nom=prop.get("nom", ""),
                    telephone=prop.get("telephone", ""),
                    courriel=prop.get("courriel", ""),
                )
                patient.proprietaire = owner
                updated = True

        if updated:
            patient.save()

    today = date.today()

    consultations_payload = []
    for c in patient.consultations.all():
        note = c.motif or c.diagnostic or ""
        prescriptions = []
        for pr in getattr(c, "prescriptions", []).all():
            prescriptions.append({
                "id": pr.id,
                "medicament": pr.medicament,
                "posologie": pr.posologie,
                "duree": pr.duree,
                "notes": getattr(pr, "notes", ""),
            })

        consultations_payload.append({
            "id": c.id,
            "date": c.date.isoformat() if getattr(c, "date", None) else "",
            "motif": getattr(c, "motif", ""),
            "diagnostic": getattr(c, "diagnostic", ""),
            "note": note,
            "prescriptions": prescriptions,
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
def ajouter_consultation(request, ident: str):

    # pass both motif and diagnostic separately so they are stored in the right model fields
    payload = {
        "dossier_id": ident,
        "date": request.data.get("date"),
        "motif": request.data.get("motif", ""),
        "diagnostic": request.data.get("diagnostic", ""),
    }
    ser = ConsultationInSerializer(data=payload)
    if not ser.is_valid():
        return Response({"error": ser.errors}, status=status.HTTP_400_BAD_REQUEST)

    consultation = ser.save()

    created_prescriptions = []
    prescriptions = request.data.get("prescriptions") or []
    for p in prescriptions:
        consignes = p.get("consignes") if p.get("consignes") is not None else p.get("notes", "")
        pres_payload = {
            "consultation_id": consultation.id,
            "medicament": p.get("medicament", ""),
            "posologie": p.get("posologie", ""),
            "duree": p.get("duree", ""),
            "notes": consignes,
        }
        ps = PrescriptionInSerializer(data=pres_payload)
        if ps.is_valid():
            pr = ps.save()
            created_prescriptions.append({"id": pr.id, "medicament": pr.medicament})

    return Response({"consultation_id": consultation.id, "prescriptions": created_prescriptions}, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def search_dossiers(request):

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



@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_create_user(request):
    """
    Créer un utilisateur (admin uniquement).
    URL : POST /api/admin/users/
    Corps attendu (JSON) :
    {
      "username": "string",
      "email": "string",
      "password": "string",
      "is_staff": true/false,
      "is_superuser": true/false,
      "is_active": true/false
    }
    """
    data = request.data or {}
    username = data.get("username")
    email = data.get("email", "")
    password = data.get("password")
    is_staff = bool(data.get("is_staff", False))
    is_superuser = bool(data.get("is_superuser", False))
    is_active = bool(data.get("is_active", True))

    if not username or not password:
        return Response(
            {"detail": "Les champs 'username' et 'password' sont obligatoires."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"detail": "Un utilisateur avec ce username existe déjà."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
    )
    user.is_staff = is_staff
    user.is_superuser = is_superuser
    user.is_active = is_active
    user.save()

    return Response(
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser,
            "is_active": user.is_active,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["DELETE"])
@permission_classes([IsAdminUser])
def admin_delete_user(request, pk: int):
    """
    Supprimer un utilisateur (admin uniquement).
    URL : DELETE /api/admin/users/<id>/
    """
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response(
            {"detail": "Utilisateur introuvable."},
            status=status.HTTP_404_NOT_FOUND,
        )

    if user == request.user:
        return Response(
            {"detail": "Vous ne pouvez pas supprimer votre propre compte."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
