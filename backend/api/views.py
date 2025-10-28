from datetime import date
from django.db.models import Prefetch
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

# Adapte ces imports à ton app
from consulter_dossier.models import Patient, Consultation, Prescription

def _years_between(d1: date | None, d2: date | None) -> int | None:
    if not d1 or not d2:
        return None
    years = d2.year - d1.year - ((d2.month, d2.day) < (d1.month, d1.day))
    return max(0, years)

@api_view(["GET"])
def consulter_dossier(request, ident: str):
    """
    Renvoie { dossier: {...} } pour satisfaire ConsulterDossier.js.
    ident peut être le dossier_id (string affiché à l'utilisateur) ou l'id (PK).
    """
    # Précharger propriétaire et consultations (+ prescriptions au besoin)
    qs = (
        Patient.objects
        .select_related("proprietaire")
        .prefetch_related(
            Prefetch(
                "consultations",
                queryset=Consultation.objects.all().prefetch_related("prescriptions"),
            )
        )
    )

    # 1) d'abord via dossier_id exact
    patient = qs.filter(dossier_id=ident).first()

    # 2) sinon, si ident est un entier -> via PK
    if patient is None:
        try:
            patient = qs.get(pk=int(ident))
        except (ValueError, Patient.DoesNotExist):
            patient = None

    if patient is None:
        return Response({"error": "Dossier introuvable"}, status=status.HTTP_404_NOT_FOUND)

    # Map EXACT aux champs attendus par ConsulterDossier.js
    today = date.today()
    age = _years_between(patient.date_naissance, today)

    # On choisit un champ de texte court pour "note" :
    # -> ici "motif" si présent, sinon "diagnostic" (sans rien inventer de plus).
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
        "age": age,  # entier en années ou null
        "sexe": patient.sexe,
        "proprietaire": patient.proprietaire.nom if patient.proprietaire else "",
        "numero_telephone": getattr(patient.proprietaire, "telephone", ""),
        "courriel": getattr(patient.proprietaire, "courriel", ""),
        "consultations": consultations_payload,
    }

    return Response({"dossier": payload}, status=status.HTTP_200_OK)
