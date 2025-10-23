from rest_framework.decorators import api_view
from rest_framework.response import Response

# stockage temporaire en mémoire
dossiers = []
consultations = []

@api_view(['POST'])
def creer_dossier(request):
    data = request.data
    dossier = {
        "id": len(dossiers) + 1,
        "nom": data.get("nom"),
        "prenom": data.get("prenom"),
        "age": data.get("age"),
        "maladie": data.get("maladie")
    }
    dossiers.append(dossier)
    return Response({"message": "Dossier créé", "dossier": dossier})

@api_view(['POST'])
def ajouter_consultation(request):
    data = request.data
    consultation = {
        "id": len(consultations) + 1,
        "dossier_id": data.get("dossier_id"),
        "date": data.get("date"),
        "note": data.get("note")
    }
    consultations.append(consultation)
    return Response({"message": "Consultation ajoutée", "consultation": consultation})
