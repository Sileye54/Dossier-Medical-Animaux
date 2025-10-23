from rest_framework.decorators import api_view
from rest_framework.response import Response

# stockage temporaire en mémoire
dossiers = []
consultations = []


@api_view(['POST'])
def creer_dossier(request):
	data = request.data
	# Expected fields: nom, espece, dateNaissance, proprietaire, sexe
	nom = data.get("nom")
	espece = data.get("espece")
	dateNaissance = data.get("dateNaissance")
	proprietaire = data.get("proprietaire")
	sexe = data.get("sexe")

	# Minimal validation
	if not nom or not espece or not proprietaire or not sexe:
		return Response({"error": "Champs manquants: nom, espece, proprietaire et sexe sont requis."}, status=400)

	dossier = {
		"id": len(dossiers) + 1,
		"nom": nom,
		"espece": espece,
		"dateNaissance": dateNaissance,
		"proprietaire": proprietaire,
		"sexe": sexe,
		"consultations": []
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
	# link to dossier if exists
	try:
		did = int(consultation['dossier_id'])
		for d in dossiers:
			if d['id'] == did:
				d['consultations'].append(consultation)
				break
	except Exception:
		pass
	return Response({"message": "Consultation ajoutée", "consultation": consultation})


@api_view(['GET'])
def consulter_dossier(request, dossier_id):
	try:
		did = int(dossier_id)
	except ValueError:
		return Response({"error": "ID dossier invalide"}, status=400)

	for d in dossiers:
		if d['id'] == did:
			return Response({"dossier": d})

	return Response({"error": "Dossier non trouvé"}, status=404)

