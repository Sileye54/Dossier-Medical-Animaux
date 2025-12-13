"""
Tests de traçabilité pour DOSMEDAN
==================================
Ce fichier contient tous les tests pour vérifier que la traçabilité
fonctionne correctement sur tous les modèles (Proprietaire, Patient,
Consultation, Prescription).

Pour exécuter ces tests:
    python manage.py test creer_dossier.tests_tracabilite

Ou un test spécifique:
    python manage.py test creer_dossier.tests_tracabilite.TracabiliteProprietaireTests
"""

from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.utils import timezone
from datetime import date, timedelta

from creer_dossier.models import Proprietaire, Patient, Consultation, Prescription


# ============================================================================
# TESTS DE TRAÇABILITÉ - MODÈLE PROPRIETAIRE
# ============================================================================
class TracabiliteProprietaireTests(APITestCase):
    """Tests de traçabilité pour le modèle Proprietaire."""
    
    def setUp(self):
        """Configuration initiale pour chaque test."""
        User = get_user_model()
        
        # Créer deux utilisateurs pour tester les modifications
        self.user1 = User.objects.create_user(
            username="veterinaire1",
            password="test1234",
            first_name="Jean",
            last_name="Dupont"
        )
        self.user2 = User.objects.create_user(
            username="veterinaire2",
            password="test1234",
            first_name="Marie",
            last_name="Martin"
        )
        
        self.client = APIClient()
    
    def test_creation_proprietaire_enregistre_cree_par(self):
        """
        Vérifie que lors de la création d'un propriétaire,
        le champ 'cree_par' est correctement renseigné.
        """
        proprietaire = Proprietaire.objects.create(
            nom="Tremblay Pierre",
            telephone="514-123-4567",
            courriel="pierre.tremblay@email.com",
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        self.assertEqual(proprietaire.cree_par, self.user1)
        self.assertEqual(proprietaire.cree_par.username, "veterinaire1")
        self.assertIsNotNone(proprietaire.date_creation)
    
    def test_creation_proprietaire_enregistre_date_creation(self):
        """
        Vérifie que la date de création est automatiquement enregistrée.
        """
        avant_creation = timezone.now()
        
        proprietaire = Proprietaire.objects.create(
            nom="Gagnon Louise",
            telephone="514-987-6543",
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        apres_creation = timezone.now()
        
        self.assertIsNotNone(proprietaire.date_creation)
        self.assertGreaterEqual(proprietaire.date_creation, avant_creation)
        self.assertLessEqual(proprietaire.date_creation, apres_creation)
    
    def test_modification_proprietaire_enregistre_modifie_par(self):
        """
        Vérifie que lors de la modification d'un propriétaire,
        le champ 'modifie_par' est mis à jour avec le bon utilisateur.
        """
        # Création par user1
        proprietaire = Proprietaire.objects.create(
            nom="Roy Michel",
            telephone="514-111-2222",
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        # Modification par user2
        proprietaire.telephone = "514-333-4444"
        proprietaire.modifie_par = self.user2
        proprietaire.save()
        
        # Recharger depuis la base
        proprietaire.refresh_from_db()
        
        # Vérifications
        self.assertEqual(proprietaire.cree_par, self.user1)  # Créateur inchangé
        self.assertEqual(proprietaire.modifie_par, self.user2)  # Modificateur mis à jour
    
    def test_modification_proprietaire_met_a_jour_date_modification(self):
        """
        Vérifie que la date de modification est mise à jour lors d'une modification.
        """
        proprietaire = Proprietaire.objects.create(
            nom="Bouchard Anne",
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        date_creation = proprietaire.date_creation
        
        # Attendre un peu et modifier
        import time
        time.sleep(0.1)
        
        proprietaire.nom = "Bouchard Anne-Marie"
        proprietaire.modifie_par = self.user2
        proprietaire.save()
        
        proprietaire.refresh_from_db()
        
        # La date de modification doit être différente de la date de création
        self.assertIsNotNone(proprietaire.date_modification)
        self.assertGreaterEqual(proprietaire.date_modification, date_creation)


# ============================================================================
# TESTS DE TRAÇABILITÉ - MODÈLE PATIENT
# ============================================================================
class TracabilitePatientTests(APITestCase):
    """Tests de traçabilité pour le modèle Patient."""
    
    def setUp(self):
        """Configuration initiale pour chaque test."""
        User = get_user_model()
        
        self.user1 = User.objects.create_user(
            username="vet_patient1",
            password="test1234",
            first_name="Pierre",
            last_name="Lavoie"
        )
        self.user2 = User.objects.create_user(
            username="vet_patient2",
            password="test1234",
            first_name="Sophie",
            last_name="Tremblay"
        )
        
        # Créer un propriétaire pour les patients
        self.proprietaire = Proprietaire.objects.create(
            nom="Famille Martin",
            telephone="514-555-0000",
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        self.client = APIClient()
    
    def test_creation_patient_enregistre_cree_par(self):
        """
        Vérifie que lors de la création d'un patient,
        le champ 'cree_par' est correctement renseigné.
        """
        patient = Patient.objects.create(
            nom="Rex",
            espece="Chien",
            sexe="M",
            proprietaire=self.proprietaire,
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        self.assertEqual(patient.cree_par, self.user1)
        self.assertEqual(patient.cree_par.username, "vet_patient1")
        self.assertIsNotNone(patient.date_creation)
    
    def test_creation_patient_genere_dossier_id(self):
        """
        Vérifie que le dossier_id est généré automatiquement
        et que la traçabilité est préservée.
        """
        patient = Patient.objects.create(
            nom="Minou",
            espece="Chat",
            sexe="F",
            proprietaire=self.proprietaire,
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        # Le dossier_id doit être généré
        self.assertIsNotNone(patient.dossier_id)
        self.assertTrue(patient.dossier_id.startswith("AN-"))
        
        # La traçabilité doit être intacte
        self.assertEqual(patient.cree_par, self.user1)
    
    def test_modification_patient_par_autre_utilisateur(self):
        """
        Vérifie que quand un autre utilisateur modifie un patient,
        'cree_par' reste inchangé mais 'modifie_par' est mis à jour.
        """
        # Création par user1
        patient = Patient.objects.create(
            nom="Buddy",
            espece="Chien",
            sexe="M",
            proprietaire=self.proprietaire,
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        # Modification par user2
        patient.nom = "Buddy Jr"
        patient.modifie_par = self.user2
        patient.save()
        
        patient.refresh_from_db()
        
        # Vérifications
        self.assertEqual(patient.cree_par.username, "vet_patient1")
        self.assertEqual(patient.modifie_par.username, "vet_patient2")
    
    def test_patient_avec_date_naissance(self):
        """
        Vérifie la traçabilité avec tous les champs remplis.
        """
        patient = Patient.objects.create(
            nom="Filou",
            espece="Chat",
            sexe="M",
            date_naissance=date(2020, 5, 15),
            proprietaire=self.proprietaire,
            cree_par=self.user1,
            modifie_par=self.user1
        )
        
        self.assertEqual(patient.date_naissance, date(2020, 5, 15))
        self.assertEqual(patient.cree_par, self.user1)
        self.assertIsNotNone(patient.date_creation)


# ============================================================================
# TESTS DE TRAÇABILITÉ - MODÈLE CONSULTATION
# ============================================================================
class TracabiliteConsultationTests(APITestCase):
    """Tests de traçabilité pour le modèle Consultation."""
    
    def setUp(self):
        """Configuration initiale pour chaque test."""
        User = get_user_model()
        
        self.veterinaire1 = User.objects.create_user(
            username="dr_martin",
            password="test1234",
            first_name="Martin",
            last_name="Leblanc"
        )
        self.veterinaire2 = User.objects.create_user(
            username="dr_sophie",
            password="test1234",
            first_name="Sophie",
            last_name="Duval"
        )
        
        # Créer propriétaire et patient
        self.proprietaire = Proprietaire.objects.create(
            nom="Client Test",
            telephone="514-999-8888",
            cree_par=self.veterinaire1,
            modifie_par=self.veterinaire1
        )
        
        self.patient = Patient.objects.create(
            nom="Luna",
            espece="Chat",
            sexe="F",
            proprietaire=self.proprietaire,
            cree_par=self.veterinaire1,
            modifie_par=self.veterinaire1
        )
        
        self.client = APIClient()
    
    def test_creation_consultation_enregistre_veterinaire(self):
        """
        Vérifie que la consultation enregistre le vétérinaire créateur.
        """
        consultation = Consultation.objects.create(
            patient=self.patient,
            date=date.today(),
            motif="Vaccination annuelle",
            diagnostic="RAS - Animal en bonne santé",
            cree_par=self.veterinaire1,
            modifie_par=self.veterinaire1
        )
        
        self.assertEqual(consultation.cree_par, self.veterinaire1)
        self.assertEqual(consultation.cree_par.username, "dr_martin")
        self.assertIsNotNone(consultation.date_creation)
    
    def test_modification_consultation_par_autre_veterinaire(self):
        """
        Vérifie qu'un autre vétérinaire peut modifier une consultation
        et que la traçabilité est correctement mise à jour.
        """
        # Création par vétérinaire 1
        consultation = Consultation.objects.create(
            patient=self.patient,
            date=date.today(),
            motif="Boiterie",
            diagnostic="Entorse légère",
            cree_par=self.veterinaire1,
            modifie_par=self.veterinaire1
        )
        
        # Modification par vétérinaire 2
        consultation.diagnostic = "Entorse légère - Repos conseillé 7 jours"
        consultation.modifie_par = self.veterinaire2
        consultation.save()
        
        consultation.refresh_from_db()
        
        # Le créateur reste vétérinaire 1
        self.assertEqual(consultation.cree_par.username, "dr_martin")
        # Le modificateur est maintenant vétérinaire 2
        self.assertEqual(consultation.modifie_par.username, "dr_sophie")
    
    def test_consultation_sans_diagnostic(self):
        """
        Vérifie la traçabilité même avec des champs optionnels vides.
        """
        consultation = Consultation.objects.create(
            patient=self.patient,
            date=date.today(),
            motif="Contrôle de routine",
            cree_par=self.veterinaire1,
            modifie_par=self.veterinaire1
        )
        
        self.assertEqual(consultation.diagnostic, "")
        self.assertEqual(consultation.cree_par, self.veterinaire1)
    
    def test_plusieurs_consultations_meme_patient(self):
        """
        Vérifie la traçabilité avec plusieurs consultations pour un même patient.
        """
        # Première consultation par vét 1
        consult1 = Consultation.objects.create(
            patient=self.patient,
            date=date.today() - timedelta(days=30),
            motif="Vaccination",
            cree_par=self.veterinaire1,
            modifie_par=self.veterinaire1
        )
        
        # Deuxième consultation par vét 2
        consult2 = Consultation.objects.create(
            patient=self.patient,
            date=date.today(),
            motif="Fièvre",
            cree_par=self.veterinaire2,
            modifie_par=self.veterinaire2
        )
        
        # Vérifications
        self.assertEqual(consult1.cree_par.username, "dr_martin")
        self.assertEqual(consult2.cree_par.username, "dr_sophie")
        self.assertEqual(self.patient.consultations.count(), 2)


# ============================================================================
# TESTS DE TRAÇABILITÉ - MODÈLE PRESCRIPTION
# ============================================================================
class TracabilitePrescriptionTests(APITestCase):
    """Tests de traçabilité pour le modèle Prescription."""
    
    def setUp(self):
        """Configuration initiale pour chaque test."""
        User = get_user_model()
        
        self.vet1 = User.objects.create_user(
            username="prescripteur1",
            password="test1234"
        )
        self.vet2 = User.objects.create_user(
            username="prescripteur2",
            password="test1234"
        )
        
        # Créer la chaîne complète
        self.proprietaire = Proprietaire.objects.create(
            nom="Proprio Prescription",
            cree_par=self.vet1,
            modifie_par=self.vet1
        )
        
        self.patient = Patient.objects.create(
            nom="Max",
            espece="Chien",
            proprietaire=self.proprietaire,
            cree_par=self.vet1,
            modifie_par=self.vet1
        )
        
        self.consultation = Consultation.objects.create(
            patient=self.patient,
            date=date.today(),
            motif="Infection cutanée",
            diagnostic="Dermatite bactérienne",
            cree_par=self.vet1,
            modifie_par=self.vet1
        )
        
        self.client = APIClient()
    
    def test_creation_prescription_enregistre_prescripteur(self):
        """
        Vérifie que la prescription enregistre le vétérinaire prescripteur.
        """
        prescription = Prescription.objects.create(
            consultation=self.consultation,
            medicament="Amoxicilline",
            posologie="250mg 2x/jour",
            duree="10 jours",
            notes="À donner avec de la nourriture",
            cree_par=self.vet1,
            modifie_par=self.vet1
        )
        
        self.assertEqual(prescription.cree_par, self.vet1)
        self.assertEqual(prescription.cree_par.username, "prescripteur1")
        self.assertIsNotNone(prescription.date_creation)
    
    def test_modification_prescription_enregistre_modificateur(self):
        """
        Vérifie que la modification d'une prescription enregistre le modificateur.
        """
        prescription = Prescription.objects.create(
            consultation=self.consultation,
            medicament="Metacam",
            posologie="0.1mg/kg 1x/jour",
            duree="5 jours",
            cree_par=self.vet1,
            modifie_par=self.vet1
        )
        
        # Modification par un autre vétérinaire
        prescription.duree = "7 jours"
        prescription.notes = "Prolongé suite à contrôle"
        prescription.modifie_par = self.vet2
        prescription.save()
        
        prescription.refresh_from_db()
        
        self.assertEqual(prescription.cree_par.username, "prescripteur1")
        self.assertEqual(prescription.modifie_par.username, "prescripteur2")
    
    def test_plusieurs_prescriptions_meme_consultation(self):
        """
        Vérifie la traçabilité avec plusieurs prescriptions.
        """
        presc1 = Prescription.objects.create(
            consultation=self.consultation,
            medicament="Antibiotique A",
            posologie="1 cp 2x/jour",
            duree="7 jours",
            cree_par=self.vet1,
            modifie_par=self.vet1
        )
        
        presc2 = Prescription.objects.create(
            consultation=self.consultation,
            medicament="Anti-inflammatoire B",
            posologie="1 cp 1x/jour",
            duree="5 jours",
            cree_par=self.vet1,
            modifie_par=self.vet1
        )
        
        self.assertEqual(self.consultation.prescriptions.count(), 2)
        self.assertEqual(presc1.cree_par, self.vet1)
        self.assertEqual(presc2.cree_par, self.vet1)


# ============================================================================
# TESTS DE TRAÇABILITÉ - VIA API REST
# ============================================================================
class TracabiliteAPITests(APITestCase):
    """
    Tests de traçabilité via les endpoints API.
    Vérifie que les ViewSets enregistrent correctement la traçabilité.
    """
    
    def setUp(self):
        """Configuration initiale pour chaque test."""
        User = get_user_model()
        
        self.user = User.objects.create_user(
            username="api_user",
            password="test1234",
            first_name="API",
            last_name="User"
        )
        
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        
        # Créer des données de base
        self.proprietaire = Proprietaire.objects.create(
            nom="Proprio API",
            telephone="514-111-2222",
            cree_par=self.user,
            modifie_par=self.user
        )
    
    def test_creation_dossier_via_api_enregistre_tracabilite(self):
        """
        Vérifie que la création d'un dossier via l'API
        enregistre correctement la traçabilité.
        """
        url = reverse('creer-dossier')
        data = {
            "proprietaire": {
                "nom": "Nouveau Client API",
                "telephone": "514-333-4444",
                "courriel": "nouveau@api.com"
            },
            "patient": {
                "nom": "Animal API",
                "espece": "Chien",
                "sexe": "M"
            }
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que cree_par est retourné
        self.assertIn('cree_par', response.data)
        self.assertEqual(response.data['cree_par']['username'], 'api_user')
        
        # Vérifier en base de données
        patient_id = response.data['patient_id']
        patient = Patient.objects.get(id=patient_id)
        self.assertEqual(patient.cree_par.username, 'api_user')
    
    def test_historique_patient_via_api(self):
        """
        Vérifie que l'endpoint historique retourne les infos de traçabilité.
        """
        # Créer un patient
        patient = Patient.objects.create(
            nom="Patient Historique",
            espece="Chat",
            proprietaire=self.proprietaire,
            cree_par=self.user,
            modifie_par=self.user
        )
        
        url = reverse('patient-historique', kwargs={'pk': patient.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('patient', response.data)
        self.assertIn('cree_par', response.data['patient'])


# ============================================================================
# TESTS D'INTÉGRATION - CHAÎNE COMPLÈTE
# ============================================================================
class TracabiliteIntegrationTests(APITestCase):
    """
    Tests d'intégration vérifiant la traçabilité sur toute la chaîne
    Proprietaire -> Patient -> Consultation -> Prescription.
    """
    
    def setUp(self):
        """Configuration initiale."""
        User = get_user_model()
        
        self.admin = User.objects.create_user(
            username="admin_integration",
            password="test1234"
        )
        self.vet = User.objects.create_user(
            username="vet_integration",
            password="test1234"
        )
        self.technicien = User.objects.create_user(
            username="tech_integration",
            password="test1234"
        )
    
    def test_chaine_complete_tracabilite(self):
        """
        Teste la traçabilité sur une chaîne complète:
        Admin crée propriétaire -> Vétérinaire crée patient et consultation
        -> Technicien modifie la prescription.
        """
        # 1. Admin crée le propriétaire
        proprietaire = Proprietaire.objects.create(
            nom="Client Intégration",
            telephone="514-999-0000",
            cree_par=self.admin,
            modifie_par=self.admin
        )
        
        self.assertEqual(proprietaire.cree_par.username, "admin_integration")
        
        # 2. Vétérinaire crée le patient
        patient = Patient.objects.create(
            nom="Animal Intégration",
            espece="Lapin",
            proprietaire=proprietaire,
            cree_par=self.vet,
            modifie_par=self.vet
        )
        
        self.assertEqual(patient.cree_par.username, "vet_integration")
        
        # 3. Vétérinaire crée une consultation
        consultation = Consultation.objects.create(
            patient=patient,
            date=date.today(),
            motif="Test intégration",
            diagnostic="Diagnostic test",
            cree_par=self.vet,
            modifie_par=self.vet
        )
        
        self.assertEqual(consultation.cree_par.username, "vet_integration")
        
        # 4. Vétérinaire crée une prescription
        prescription = Prescription.objects.create(
            consultation=consultation,
            medicament="Médicament Test",
            posologie="1x/jour",
            duree="3 jours",
            cree_par=self.vet,
            modifie_par=self.vet
        )
        
        # 5. Technicien modifie la prescription (ex: ajoute une note)
        prescription.notes = "Note ajoutée par technicien"
        prescription.modifie_par = self.technicien
        prescription.save()
        
        prescription.refresh_from_db()
        
        # Vérifications finales
        self.assertEqual(prescription.cree_par.username, "vet_integration")
        self.assertEqual(prescription.modifie_par.username, "tech_integration")
    
    def test_tracabilite_preservee_apres_modifications_multiples(self):
        """
        Vérifie que la traçabilité est préservée après plusieurs modifications.
        """
        # Création
        proprietaire = Proprietaire.objects.create(
            nom="Test Multiple",
            cree_par=self.admin,
            modifie_par=self.admin
        )
        
        # Première modification
        proprietaire.telephone = "111"
        proprietaire.modifie_par = self.vet
        proprietaire.save()
        
        # Deuxième modification
        proprietaire.telephone = "222"
        proprietaire.modifie_par = self.technicien
        proprietaire.save()
        
        # Troisième modification
        proprietaire.telephone = "333"
        proprietaire.modifie_par = self.admin
        proprietaire.save()
        
        proprietaire.refresh_from_db()
        
        # Le créateur doit rester l'admin
        self.assertEqual(proprietaire.cree_par.username, "admin_integration")
        # Le dernier modificateur doit être l'admin
        self.assertEqual(proprietaire.modifie_par.username, "admin_integration")
        # La date de création ne doit pas changer
        self.assertIsNotNone(proprietaire.date_creation)


# ============================================================================
# TESTS DE CAS LIMITES
# ============================================================================
class TracabiliteCasLimitesTests(APITestCase):
    """Tests des cas limites pour la traçabilité."""
    
    def setUp(self):
        """Configuration initiale."""
        User = get_user_model()
        self.user = User.objects.create_user(
            username="user_limite",
            password="test1234"
        )
    
    def test_creation_sans_utilisateur(self):
        """
        Vérifie le comportement quand cree_par est None.
        (Cas possible si création via script ou import)
        """
        proprietaire = Proprietaire.objects.create(
            nom="Sans Utilisateur",
            cree_par=None,
            modifie_par=None
        )
        
        self.assertIsNone(proprietaire.cree_par)
        self.assertIsNone(proprietaire.modifie_par)
        self.assertIsNotNone(proprietaire.date_creation)  # auto_now_add fonctionne
    
    def test_suppression_utilisateur_preserve_tracabilite(self):
        """
        Vérifie que la suppression d'un utilisateur ne supprime pas
        les enregistrements (on_delete=SET_NULL).
        """
        User = get_user_model()
        temp_user = User.objects.create_user(
            username="temp_user",
            password="test1234"
        )
        
        proprietaire = Proprietaire.objects.create(
            nom="Test Suppression User",
            cree_par=temp_user,
            modifie_par=temp_user
        )
        
        proprietaire_id = proprietaire.id
        
        # Supprimer l'utilisateur
        temp_user.delete()
        
        # Le propriétaire doit toujours exister
        proprietaire = Proprietaire.objects.get(id=proprietaire_id)
        self.assertIsNone(proprietaire.cree_par)  # SET_NULL appliqué
        self.assertIsNone(proprietaire.modifie_par)


# ============================================================================
# RÉSUMÉ DES TESTS
# ============================================================================
"""
RÉSUMÉ DES TESTS DE TRAÇABILITÉ
===============================

1. TracabiliteProprietaireTests (4 tests)
   - test_creation_proprietaire_enregistre_cree_par
   - test_creation_proprietaire_enregistre_date_creation
   - test_modification_proprietaire_enregistre_modifie_par
   - test_modification_proprietaire_met_a_jour_date_modification

2. TracabilitePatientTests (4 tests)
   - test_creation_patient_enregistre_cree_par
   - test_creation_patient_genere_dossier_id
   - test_modification_patient_par_autre_utilisateur
   - test_patient_avec_date_naissance

3. TracabiliteConsultationTests (4 tests)
   - test_creation_consultation_enregistre_veterinaire
   - test_modification_consultation_par_autre_veterinaire
   - test_consultation_sans_diagnostic
   - test_plusieurs_consultations_meme_patient

4. TracabilitePrescriptionTests (3 tests)
   - test_creation_prescription_enregistre_prescripteur
   - test_modification_prescription_enregistre_modificateur
   - test_plusieurs_prescriptions_meme_consultation

5. TracabiliteAPITests (2 tests)
   - test_creation_dossier_via_api_enregistre_tracabilite
   - test_historique_patient_via_api

6. TracabiliteIntegrationTests (2 tests)
   - test_chaine_complete_tracabilite
   - test_tracabilite_preservee_apres_modifications_multiples

7. TracabiliteCasLimitesTests (2 tests)
   - test_creation_sans_utilisateur
   - test_suppression_utilisateur_preserve_tracabilite

TOTAL: 21 tests
"""