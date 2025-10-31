from rest_framework import serializers
from .models import Proprietaire, Patient, Consultation

class ProprietaireInSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proprietaire
        fields = ["nom", "telephone", "courriel"]

class PatientInSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["nom", "espece", "date_naissance", "sexe"]

class ConsultationInSerializer(serializers.ModelSerializer):
    class Meta:
        model = Consultation
        fields = ["date", "motif", "diagnostic"]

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
