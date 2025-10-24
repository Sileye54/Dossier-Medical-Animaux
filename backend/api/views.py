from rest_framework.decorators import api_view
from rest_framework.response import Response

dossiers = []
consultations = []


@api_view(['POST'])
def creer_dossier(request):
	data = request.data
	nom = data.get("nom")
	espece = data.get("espece")
	age = data.get("age")
	proprietaire = data.get("proprietaire")
	numero_telephone = data.get("numero_telephone")
	courriel = data.get("courriel")
	sexe = data.get("sexe")

	if not nom or not espece or not proprietaire or not sexe:
		return Response({"error": "Champs manquants: nom, espece, proprietaire et sexe sont requis."}, status=400)

	dossier = {
		"id": len(dossiers) + 1,
		"nom": nom,
		"espece": espece,
		"age": age,
		"proprietaire": proprietaire,
		"sexe": sexe,
		"numero_telephone": numero_telephone,
		"courriel": courriel,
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

