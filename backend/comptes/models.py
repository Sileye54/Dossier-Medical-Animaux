from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model


class Role(models.Model):
    """
    Rôle métier dans l'application (ex: ADMIN, VETO, ASSISTANT, RECEPTION).
    Un utilisateur peut avoir plusieurs rôles.
    """

    # par exemple : "ADMIN", "VETO", "ASSISTANT"
    code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Identifiant technique du rôle (ex: ADMIN, VETO)",
    )

    # ex : "Administrateur de la clinique"
    nom = models.CharField(
        max_length=100,
        help_text="Nom lisible du rôle (ex: Administrateur, Vétérinaire)",
    )

    description = models.TextField(
        blank=True,
        default="",
        help_text="Description du rôle et de ses responsabilités.",
    )

    # lien ManyToMany avec les utilisateurs
    users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="roles",
        blank=True,
        help_text="Utilisateurs possédant ce rôle.",
    )

    class Meta:
        verbose_name = "Rôle"
        verbose_name_plural = "Rôles"
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} — {self.nom}"


class UserProfile(models.Model):
    """
    Informations complémentaires liées à un utilisateur.
    Utilisé ici pour forcer le changement de mot de passe au premier login.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    must_change_password = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateur"

    def __str__(self) -> str:
        return f"Profil de {self.user.username}"


@receiver(post_save, sender=get_user_model())
def _ensure_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)
