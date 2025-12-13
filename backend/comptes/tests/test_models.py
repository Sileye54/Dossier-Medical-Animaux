from django.test import TestCase
from django.contrib.auth import get_user_model
from comptes.models import Role, UserProfile


class RoleModelTests(TestCase):
    """Tests pour le modèle Role"""
    
    def test_role_creation(self):
        """Test création d'un rôle"""
        role = Role.objects.create(
            code='ADMIN',
            nom='Administrateur',
            description='Accès complet à toutes les fonctionnalités'
        )
        
        self.assertEqual(role.code, 'ADMIN')
        self.assertEqual(role.nom, 'Administrateur')
        self.assertIn('Accès complet', role.description)
        self.assertEqual(str(role), 'ADMIN — Administrateur')
    
    def test_role_unique_code(self):
        """Test que le code du rôle est unique"""
        Role.objects.create(code='ADMIN', nom='Admin')
        
        # Tentative de créer un deuxième rôle avec le même code
        with self.assertRaises(Exception):
            Role.objects.create(code='ADMIN', nom='Administrateur 2')
    
    def test_role_ordering(self):
        """Test l'ordre par défaut des rôles (par code)"""
        Role.objects.create(code='VETO', nom='Vétérinaire')
        Role.objects.create(code='ADMIN', nom='Administrateur')
        Role.objects.create(code='ASSISTANT', nom='Assistant')
        
        roles = Role.objects.all()
        self.assertEqual(roles[0].code, 'ADMIN')  # A
        self.assertEqual(roles[1].code, 'ASSISTANT')  # A
        self.assertEqual(roles[2].code, 'VETO')  # V


class UserProfileTests(TestCase):
    """Tests pour le modèle UserProfile"""
    
    def test_profile_auto_creation(self):
        """Test que le UserProfile est créé automatiquement à la création d'un utilisateur"""
        User = get_user_model()
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Vérifier que le profile a été créé
        self.assertTrue(hasattr(user, 'profile'))
        self.assertIsInstance(user.profile, UserProfile)
        self.assertEqual(user.profile.user, user)
    
    def test_profile_must_change_password_default(self):
        """Test la valeur par défaut de must_change_password"""
        User = get_user_model()
        user = User.objects.create_user(
            username='testuser2',
            password='testpass123'
        )
        
        self.assertFalse(user.profile.must_change_password)
    
    def test_profile_string_representation(self):
        """Test la représentation en string du profil"""
        User = get_user_model()
        user = User.objects.create_user(
            username='vetoprofile',
            password='testpass123'
        )
        
        self.assertEqual(str(user.profile), f'Profil de {user.username}')


class UserRoleRelationshipTests(TestCase):
    """Tests pour la relation ManyToMany entre User et Role"""
    
    def setUp(self):
        self.User = get_user_model()
        self.user = self.User.objects.create_user(
            username='multi_role_user',
            password='testpass123'
        )
        
        self.admin_role = Role.objects.create(code='ADMIN', nom='Administrateur')
        self.veto_role = Role.objects.create(code='VETO', nom='Vétérinaire')
        self.assistant_role = Role.objects.create(code='ASSISTANT', nom='Assistant')
    
    def test_user_can_have_multiple_roles(self):
        """Test qu'un utilisateur peut avoir plusieurs rôles"""
        self.user.roles.add(self.admin_role, self.veto_role)
        
        self.assertEqual(self.user.roles.count(), 2)
        self.assertIn(self.admin_role, self.user.roles.all())
        self.assertIn(self.veto_role, self.user.roles.all())
    
    def test_role_can_have_multiple_users(self):
        """Test qu'un rôle peut être assigné à plusieurs utilisateurs"""
        user1 = self.User.objects.create_user(username='user1', password='pass1')
        user2 = self.User.objects.create_user(username='user2', password='pass2')
        
        self.admin_role.users.add(user1, user2)
        
        self.assertEqual(self.admin_role.users.count(), 2)
        self.assertIn(user1, self.admin_role.users.all())
        self.assertIn(user2, self.admin_role.users.all())
    
    def test_get_user_role_codes(self):
        """Test la récupération des codes de rôles d'un utilisateur"""
        self.user.roles.add(self.admin_role, self.veto_role)
        
        role_codes = list(self.user.roles.values_list('code', flat=True))
        
        self.assertEqual(len(role_codes), 2)
        self.assertIn('ADMIN', role_codes)
        self.assertIn('VETO', role_codes)
        self.assertNotIn('ASSISTANT', role_codes)
    
    def test_remove_role_from_user(self):
        """Test la suppression d'un rôle d'un utilisateur"""
        self.user.roles.add(self.admin_role, self.veto_role, self.assistant_role)
        self.assertEqual(self.user.roles.count(), 3)
        
        # Retirer un rôle
        self.user.roles.remove(self.assistant_role)
        self.assertEqual(self.user.roles.count(), 2)
        self.assertNotIn(self.assistant_role, self.user.roles.all())
    
    def test_clear_all_roles_from_user(self):
        """Test la suppression de tous les rôles d'un utilisateur"""
        self.user.roles.add(self.admin_role, self.veto_role)
        self.assertEqual(self.user.roles.count(), 2)
        
        # Vider tous les rôles
        self.user.roles.clear()
        self.assertEqual(self.user.roles.count(), 0)