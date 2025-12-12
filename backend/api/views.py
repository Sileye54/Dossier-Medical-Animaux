from datetime import date
from secrets import choice
from django.db.models import Prefetch, Q
from django.contrib.auth import get_user_model 

from rest_framework.decorators import api_view, permission_classes  
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAdminUser, IsAuthenticated  

from comptes.models import Role, UserProfile
from creer_dossier.models import Patient, Consultation, Prescription, Proprietaire
from creer_dossier.serializers import (
    ConsultationInSerializer,
    PrescriptionInSerializer,
)

User = get_user_model()


DEFAULT_ROLE_DEFINITIONS = {
    "ADMIN": {
        "nom": "Administrateur",
        "description": "Accès complet à l'application.",
    },
    "VETO": {
        "nom": "Vétérinaire",
        "description": "Gère les dossiers médicaux et consultations.",
    },
    "ASSISTANT": {
        "nom": "Assistant vétérinaire",
        "description": "Aide à la gestion des dossiers et rendez-vous.",
    },
    "RECEPTION": {
        "nom": "Réceptionniste",
        "description": "Gère l'accueil et la prise de rendez-vous.",
    },
}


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


def _get_or_create_profile(user: User) -> UserProfile:
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


def _user_brief(user: User | None) -> dict | None:
    if not user:
        return None
    full_name = f"{user.first_name} {user.last_name}".strip()
    return {
        "id": user.id,
        "username": user.username,
        "full_name": full_name or user.username,
        "email": user.email,
    }


def _role_code_from_payload(payload_role) -> str | None:
    if not payload_role:
        return None
    if isinstance(payload_role, dict):
        payload_role = (
            payload_role.get("code")
            or payload_role.get("value")
            or payload_role.get("role")
        )
    if not payload_role:
        return None
    normalized = str(payload_role).strip().upper()
    mapping = {
        "ADMIN": "ADMIN",
        "ADM": "ADMIN",
        "ADMINISTRATEUR": "ADMIN",
        "VET": "VETO",
        "VETO": "VETO",
        "VETERINAIRE": "VETO",
        "ASSISTANT": "ASSISTANT",
        "ASSIST": "ASSISTANT",
    }
    return mapping.get(normalized, normalized)


def _get_or_create_role_obj(role_code: str | None) -> Role | None:
    if not role_code:
        return None
    defaults = DEFAULT_ROLE_DEFINITIONS.get(
        role_code,
        {"nom": role_code.title(), "description": ""},
    )
    role_obj, _ = Role.objects.get_or_create(
        code=role_code,
        defaults=defaults,
    )
    return role_obj


def _serialize_user(user: User) -> dict:
    profile = _get_or_create_profile(user)
    roles_qs = getattr(user, "roles", Role.objects.none()).all()
    roles = [
        {
            "id": r.id,
            "code": r.code,
            "nom": r.nom,
            "description": r.description,
        }
        for r in roles_qs
    ]
    role_codes = [r["code"] for r in roles]
    if not role_codes:
        if user.is_superuser or user.is_staff:
            role_codes.append("ADMIN")
        else:
            role_codes.append("ASSISTANT")

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "first_name": getattr(user, "first_name", ""),
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
        "is_active": user.is_active,
        "roles": role_codes,
        "must_change_password": bool(profile.must_change_password),
    }


def _generate_temp_password(length: int = 10) -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789!@#$%?"
    return "".join(choice(alphabet) for _ in range(length))


@api_view(["GET", "PUT", "PATCH"])
def consulter_dossier(request, ident: str):
    qs = (
        Patient.objects
        .select_related("proprietaire", "cree_par")
        .prefetch_related(
            Prefetch(
                "consultations",
                queryset=Consultation.objects.select_related("cree_par").prefetch_related("prescriptions").all()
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
            "cree_par": _user_brief(getattr(c, "cree_par", None)),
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
        "cree_par": _user_brief(getattr(patient, "cree_par", None)),
        "consultations": consultations_payload,
    }

    return Response({"dossier": payload}, status=status.HTTP_200_OK)


@api_view(["POST"])
def ajouter_consultation(request, ident: str):

    payload = {
        "dossier_id": ident,
        "date": request.data.get("date"),
        "motif": request.data.get("motif", ""),
        "diagnostic": request.data.get("diagnostic", ""),
    }
    ser = ConsultationInSerializer(data=payload, context={"request": request})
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
        ps = PrescriptionInSerializer(data=pres_payload, context={"request": request})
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

    qs = Patient.objects.select_related("proprietaire", "cree_par")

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
            "cree_par": _user_brief(getattr(p, "cree_par", None)),
        })

    return Response({"results": results, "total": total, "limit": limit, "offset": offset}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_dossiers(request):
    """
    Retourne l'ensemble des dossiers patients (avec pagination légère).
    """
    try:
        limit = int(request.GET.get("limit", 200))
    except Exception:
        limit = 200
    try:
        offset = int(request.GET.get("offset", 0))
    except Exception:
        offset = 0

    limit = max(1, min(limit, 500))
    offset = max(0, offset)

    qs = (
        Patient.objects
        .select_related("proprietaire", "cree_par")
        .order_by("-id")
    )
    total = qs.count()
    matches = qs[offset:offset+limit]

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
            "cree_par": _user_brief(getattr(p, "cree_par", None)),
        })

    return Response(
        {"results": results, "total": total, "limit": limit, "offset": offset},
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def search_proprietaires(request):
    """
    Recherche de propriétaires (nom, téléphone, courriel).
    """
    q = request.GET.get("q", "") or ""
    try:
        limit = int(request.GET.get("limit", 20))
    except Exception:
        limit = 20
    try:
        offset = int(request.GET.get("offset", 0))
    except Exception:
        offset = 0
    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    qs = Proprietaire.objects.all()
    if q.strip():
        q = q.strip()
        filters = (
            Q(nom__icontains=q)
            | Q(telephone__icontains=q)
            | Q(courriel__icontains=q)
        )
        qs = qs.filter(filters)

    total = qs.count()
    matches = qs.order_by("nom")[offset : offset + limit]

    results = [
        {
            "id": p.id,
            "nom": p.nom,
            "telephone": p.telephone,
            "courriel": p.courriel,
        }
        for p in matches
    ]

    return Response(
        {"results": results, "total": total, "limit": limit, "offset": offset},
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def auth_me(request):
    """
    Retourne l'utilisateur authentifié et ses rôles applicatifs.
    Ajoute un rôle de secours si aucun rôle explicite n'est associé.
    """
    user = request.user
    profile = _get_or_create_profile(user)

    roles_qs = getattr(user, "roles", Role.objects.none()).all()
    roles = [
        {
            "id": r.id,
            "code": r.code,
            "nom": r.nom,
            "description": r.description,
        }
        for r in roles_qs
    ]

    role_codes = [r["code"] for r in roles]
    if not role_codes:
        if user.is_superuser or user.is_staff:
            roles.append(
                {
                    "id": None,
                    "code": "ADMIN",
                    "nom": "Administrateur",
                    "description": "Accès complet (dérivé des droits staff/superuser).",
                }
            )
        else:
            roles.append(
                {
                    "id": None,
                    "code": "ASSISTANT",
                    "nom": "Assistant vétérinaire",
                    "description": "Rôle par défaut si aucun rôle n'est affecté.",
                }
            )
        role_codes = [r["code"] for r in roles]

    payload = {
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser,
            "is_active": user.is_active,
        },
        "roles": roles,
        "role_codes": role_codes,
        "must_change_password": bool(profile.must_change_password),
    }
    return Response(payload, status=status.HTTP_200_OK)



@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def admin_users(request):
    """
    GET : lister les utilisateurs.
    POST : créer un utilisateur (avec mot de passe temporaire + rôle).
    """
    if request.method == "GET":
        users = User.objects.all().order_by("username")
        return Response({"results": [_serialize_user(u) for u in users]}, status=status.HTTP_200_OK)

    data = request.data or {}
    username = data.get("username")
    email = data.get("email", "")
    password = data.get("password") or _generate_temp_password()
    is_staff = bool(data.get("is_staff", False))
    is_superuser = bool(data.get("is_superuser", False))
    is_active = bool(data.get("is_active", True))
    must_change_password = bool(data.get("must_change_password", True))
    role_code = _role_code_from_payload(data.get("role"))
    first_name = data.get("first_name", "") or data.get("nom", "")

    # Staff flag par défaut pour l'admin
    if role_code == "ADMIN":
        is_staff = True
        is_superuser = True

    if not username:
        return Response(
            {"detail": "Le champ 'username' est obligatoire."},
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
        first_name=first_name,
    )
    user.is_staff = is_staff
    user.is_superuser = is_superuser
    user.is_active = is_active
    user.save()

    # Rôle métier
    if role_code:
        role_obj = _get_or_create_role_obj(role_code)
        if role_obj:
            role_obj.users.add(user)

    # Profil pour forcer le changement de mot de passe
    profile = _get_or_create_profile(user)
    profile.must_change_password = must_change_password
    profile.save()

    payload = _serialize_user(user)
    payload["temporary_password"] = password
    return Response(payload, status=status.HTTP_201_CREATED)


@api_view(["PATCH", "DELETE"])
@permission_classes([IsAdminUser])
def admin_user_detail(request, pk: int):
    """
    PATCH : réinitialiser le mot de passe ou mettre à jour le flag must_change_password.
    DELETE : supprimer un utilisateur.
    """
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({"detail": "Utilisateur introuvable."}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "DELETE":
        if user == request.user:
            return Response({"detail": "Vous ne pouvez pas supprimer votre propre compte."}, status=status.HTTP_400_BAD_REQUEST)
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    data = request.data or {}
    new_password = data.get("password")
    must_change_password = data.get("must_change_password")
    role_code = _role_code_from_payload(data.get("role"))
    if new_password:
        user.set_password(new_password)
    if role_code:
        role_obj = _get_or_create_role_obj(role_code)
        if role_obj:
            role_obj.users.add(user)
    profile = _get_or_create_profile(user)
    if must_change_password is not None:
        profile.must_change_password = bool(must_change_password)
    if new_password:
        profile.must_change_password = True
    profile.save()
    user.save()
    payload = _serialize_user(user)
    if new_password:
        payload["temporary_password"] = new_password
    return Response(payload, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def change_password(request):
    data = request.data or {}
    old_password = data.get("old_password")
    new_password = data.get("new_password")
    if not old_password or not new_password:
        return Response({"detail": "Les champs 'old_password' et 'new_password' sont requis."}, status=status.HTTP_400_BAD_REQUEST)
    user = request.user
    if not user.check_password(old_password):
        return Response({"detail": "Ancien mot de passe incorrect."}, status=status.HTTP_400_BAD_REQUEST)
    user.set_password(new_password)
    user.save()
    profile = _get_or_create_profile(user)
    profile.must_change_password = False
    profile.save()
    return Response({"detail": "Mot de passe mis à jour."}, status=status.HTTP_200_OK)
