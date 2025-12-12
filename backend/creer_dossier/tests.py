from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.utils import timezone

from creer_dossier.models import Proprietaire, Patient, Consultation, Prescription


class DossierPDFExportTests(APITestCase):
    def setUp(self):
        # Utilisateur pour IsAuthenticated
        User = get_user_model()
        self.user = User.objects.create_user(
            username="vet",
            password="test1234"
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # Création du propriétaire
        self.proprietaire = Proprietaire.objects.create(
            nom="Dupont Jean",
            telephone="514-555-1234",
            courriel="jean.dupont@example.com",
            cree_par=self.user,
            modifie_par=self.user,
        )

        # Création du patient
        self.patient = Patient.objects.create(
            proprietaire=self.proprietaire,
            dossier_id="DOS-001",
            nom="Rex",
            espece="Chien",
            sexe="M",
            cree_par=self.user,
            modifie_par=self.user,
        )

        # Consultation
        self.consultation = Consultation.objects.create(
            patient=self.patient,
            date=timezone.now().date(),
            motif="Fièvre et abattement",
            diagnostic="Infection bactérienne",
            cree_par=self.user,
            modifie_par=self.user,
        )

        # Prescription
        self.prescription = Prescription.objects.create(
            consultation=self.consultation,
            medicament="Metacam",
            posologie="0.1 mg/kg une fois par jour",
            duree="5 jours",
            notes="Revoir si pas d'amélioration",
            cree_par=self.user,
            modifie_par=self.user,
        )

    def test_export_pdf_par_dossier_id(self):
        """
        Vérifie que l'endpoint /dossiers/<dossier_id>/pdf/ renvoie un PDF valide.
        """
        url = reverse('generate-dossier-pdf', kwargs={'identifier': 'DOS-001'})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        # Le contenu ne doit pas être vide
        self.assertGreater(len(response.content), 500)

        # Vérifie que le header Content-Disposition contient bien le nom de fichier
        self.assertIn('attachment; filename="dossier_DOS-001_', response['Content-Disposition'])

    def test_export_pdf_par_patient_id(self):
        """
        Vérifie que l'endpoint /patients/<id>/pdf/ renvoie un PDF valide.
        """
        url = reverse('generate-patient-pdf', kwargs={'identifier': self.patient.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertGreater(len(response.content), 500)

    def test_export_pdf_dossier_inexistant(self):
        """
        Vérifie que l'API renvoie 404 si le dossier n'existe pas.
        """
        url = reverse('generate-dossier-pdf', kwargs={'identifier': 'INCONNU'})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('error', response.data)


