from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from creer_dossier.models import Patient, Proprietaire
from comptes.models import Role

class PatientViewSetTests(TestCase):  # CORRECT : commence par "Test"
    """Tests pour les fonctionnalités CRUD des patients"""
    
    def setUp(self):
        self.client = APIClient()
        
        # Créer rôles
        self.admin_role = Role.objects.create(code='ADMIN', nom='Administrateur')
        self.veto_role = Role.objects.create(code='VETO', nom='Vétérinaire')
        self.assistant_role = Role.objects.create(code='ASSISTANT', nom='Assistant')
        
        # Créer utilisateurs
        self.admin = get_user_model().objects.create_user(
            username='admin_test', password='testpass123'
        )
        self.admin.roles.add(self.admin_role)
        
        self.veto = get_user_model().objects.create_user(
            username='veto_test', password='testpass123'
        )
        self.veto.roles.add(self.veto_role)
        
        self.assistant = get_user_model().objects.create_user(
            username='assistant_test', password='testpass123'
        )
        self.assistant.roles.add(self.assistant_role)
        
        # Créer un patient de test
        self.proprietaire = Proprietaire.objects.create(nom="Test Propriétaire")
        self.patient = Patient.objects.create(
            nom="Rex Test",
            espece="Chien",
            sexe="MALE",
            proprietaire=self.proprietaire
        )
    
    def test_patient_deletion_by_admin(self):
        """Test qu'un ADMIN peut supprimer un dossier"""
        self.client.force_authenticate(user=self.admin)
        
        response = self.client.delete(f'/api/patients/{self.patient.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('success', response.data)
        self.assertTrue(response.data['success'])
    
    def test_patient_deletion_by_veto(self):
        """Test qu'un VETO peut supprimer un dossier"""
        self.client.force_authenticate(user=self.veto)
        
        response = self.client.delete(f'/api/patients/{self.patient.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_patient_deletion_blocked_for_assistant(self):
        """Test qu'un ASSISTANT ne peut PAS supprimer"""
        self.client.force_authenticate(user=self.assistant)
        
        response = self.client.delete(f'/api/patients/{self.patient.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('permission_denied', response.data.get('code', ''))