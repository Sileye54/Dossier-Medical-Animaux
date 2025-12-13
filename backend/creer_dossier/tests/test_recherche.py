from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from creer_dossier.models import Patient, Proprietaire

class RechercheAvanceeTests(TestCase):  # CORRECT : commence par "Test"
    """Tests pour la recherche avancée"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            username='test_user', password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        # Créer données de test
        proprio1 = Proprietaire.objects.create(nom="Martin", telephone="514-111-2222")
        proprio2 = Proprietaire.objects.create(nom="Dubois", telephone="514-333-4444")
        
        Patient.objects.create(nom="Rex", espece="Chien", sexe="MALE", proprietaire=proprio1)
        Patient.objects.create(nom="Minou", espece="Chat", sexe="FEMELLE", proprietaire=proprio2)
        Patient.objects.create(nom="Médor", espece="Chien", sexe="MALE", proprietaire=proprio1)
    
    def test_recherche_par_nom(self):
        """Test recherche par nom d'animal"""
        response = self.client.get('/api/recherche-avancee/?nom=rex')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['nom'], 'Rex')
    
    def test_recherche_par_espece(self):
        """Test filtrage par espèce"""
        response = self.client.get('/api/recherche-avancee/?espece=Chat')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['espece'], 'Chat')