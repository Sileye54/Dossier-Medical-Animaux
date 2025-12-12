from rest_framework import serializers
from django.db.models import Q
from .models import Proprietaire, Patient, Consultation, Prescription

# ============================================================================
# AJOUTER CES NOUVEAUX SERIALIZERS ICI (pour afficher la traçabilité)
# ============================================================================
class UtilisateurInfoSerializer(serializers.Serializer):
    """
    Serializer pour afficher les informations d'un utilisateur
    dans les champs de traçabilité.
    """
    id = serializers.IntegerField()
    username = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    email = serializers.EmailField()
    
    def to_representation(self, instance):
        if instance is None:
            return None
        return {
            'id': instance.id,
            'username': instance.username,
            'nom_complet': f"{instance.first_name} {instance.last_name}".strip() or instance.username,
            'email': instance.email,
        }


class TracabiliteSerializer(serializers.Serializer):
    """
    Serializer pour afficher les informations de traçabilité complètes.
    """
    cree_par = UtilisateurInfoSerializer(read_only=True)
    date_creation = serializers.DateTimeField(read_only=True)
    modifie_par = UtilisateurInfoSerializer(read_only=True)
    date_modification = serializers.DateTimeField(read_only=True)
# ============================================================================


class ProprietaireInSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proprietaire
        fields = ["nom", "telephone", "courriel"]

class PatientInSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["nom", "espece", "date_naissance", "sexe"]

class ConsultationInSerializer(serializers.Serializer):
    dossier_id = serializers.CharField()
    date = serializers.DateField()
    motif = serializers.CharField(required=False, allow_blank=True, default="")
    diagnostic = serializers.CharField(required=False, allow_blank=True, default="")
    note = serializers.CharField(required=False, allow_blank=True, default="")

    def create(self, validated_data):
        from .models import Patient, Consultation

        ident = validated_data["dossier_id"]
        patient = Patient.objects.filter(dossier_id=ident).first()
        if patient is None and ident.isdigit():
            patient = Patient.objects.filter(pk=int(ident)).first()
        if patient is None:
            raise serializers.ValidationError("Dossier introuvable")

        motif = validated_data.get("motif") or validated_data.get("note", "")
        diagnostic = validated_data.get("diagnostic") or ""
        
        # ← AJOUTER : Récupérer l'utilisateur du contexte
        user = self.context.get('request').user if self.context.get('request') else None
        
        consultation = Consultation.objects.create(
            patient=patient,
            date=validated_data["date"],
            motif=motif,
            diagnostic=diagnostic,
            cree_par=user,      # ← AJOUTER
            modifie_par=user    # ← AJOUTER
        )
        return consultation

class PrescriptionInSerializer(serializers.ModelSerializer):
    consultation_id = serializers.IntegerField()

    class Meta:
        model = Prescription
        fields = ["consultation_id", "medicament", "posologie", "duree", "notes"]

    def create(self, validated_data):
        cid = validated_data.pop("consultation_id")
        consultation = Consultation.objects.get(pk=cid)

        # ← AJOUTER : Récupérer l'utilisateur du contexte
        user = self.context.get('request').user if self.context.get('request') else None
        
        return Prescription.objects.create(
            consultation=consultation,
            cree_par=user,      # ← AJOUTER
            modifie_par=user,   # ← AJOUTER 
            **validated_data)


class DossierCreateSerializer(serializers.Serializer):
    proprietaire_id = serializers.IntegerField(required=False)
    proprietaire = ProprietaireInSerializer()
    patient = PatientInSerializer()

    def create(self, validated_data):
        proprietaire_data = validated_data.pop("proprietaire")
        patient_data = validated_data.pop("patient")
        proprietaire_id = validated_data.pop("proprietaire_id", None)

        # ← AJOUTER : Récupérer l'utilisateur du contexte
        user = self.context.get('request').user if self.context.get('request') else None

        proprietaire = None
        if proprietaire_id:
            proprietaire = Proprietaire.objects.filter(pk=proprietaire_id).first()

        phone = (proprietaire_data.get("telephone") or "").strip()
        courriel = (proprietaire_data.get("courriel") or "").strip().lower()
        nom = (proprietaire_data.get("nom") or "").strip()

        if not proprietaire:
            filters = Q()
            if phone:
                filters |= Q(telephone__iexact=phone)
            if courriel:
                filters |= Q(courriel__iexact=courriel)
            if not filters and nom:
                filters = Q(nom__iexact=nom)

            if filters:
                proprietaire = Proprietaire.objects.filter(filters).first()

        if proprietaire:
            updated = False
            if phone and not proprietaire.telephone:
                proprietaire.telephone = phone
                updated = True
            if courriel and not proprietaire.courriel:
                proprietaire.courriel = courriel
                updated = True
            if nom and proprietaire.nom != nom:
                proprietaire.nom = nom
                updated = True
            if updated:
                proprietaire.modifie_par = user  # ← AJOUTER
                proprietaire.save()
        else:
            proprietaire = Proprietaire.objects.create(
                nom=nom,
                telephone=phone,
                courriel=courriel,
                cree_par=user,      # ← AJOUTER
                modifie_par=user    # ← AJOUTER
            )

        patient = Patient.objects.create(
            proprietaire=proprietaire,
            cree_par=user,      # ← AJOUTER
            modifie_par=user,   # ← AJOUTER 
            **patient_data
        )
        
        return {
            "patient_id": patient.id,
            
            "dossier_id": patient.dossier_id,      # ← AJOUTER
            "proprietaire_id": proprietaire.id,    # ← AJOUTER
            "cree_par": {                          # ← AJOUTER
                "id": user.id if user else None,
                "username": user.username if user else None,
            }    
        }

class DeleteResponseSerializer(serializers.Serializer):
    """
    Serializer pour les réponses de suppression.
    """
    success = serializers.BooleanField()
    message = serializers.CharField()
    dossier_id = serializers.CharField(required=False)
    patient_id = serializers.IntegerField(required=False)
    supprime_par = serializers.DictField(required=False)
    
    class Meta:
        fields = ['success', 'message', 'dossier_id', 'patient_id', 'supprime_par']