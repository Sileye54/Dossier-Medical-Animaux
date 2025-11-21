from rest_framework import serializers
from .models import Proprietaire, Patient, Consultation, Prescription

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
    # legacy support for older clients that sent a single `note` field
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
        consultation = Consultation.objects.create(
            patient=patient,
            date=validated_data["date"],
            motif=motif,
            diagnostic=diagnostic,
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
        return Prescription.objects.create(consultation=consultation, **validated_data)


class DossierCreateSerializer(serializers.Serializer):
    proprietaire = ProprietaireInSerializer()
    patient = PatientInSerializer()

    def create(self, validated_data):
        proprietaire_data = validated_data.pop("proprietaire")
        patient_data = validated_data.pop("patient")
        proprietaire = Proprietaire.objects.create(**proprietaire_data)
        patient = Patient.objects.create(proprietaire=proprietaire, **patient_data)
        return {
            "patient_id": patient.id
        }
