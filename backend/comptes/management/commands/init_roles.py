from django.core.management.base import BaseCommand
from comptes.models import Role

class Command(BaseCommand):
    help = "Créer les rôles par défaut dans la base de données."

    DEFAULT_ROLES = [
        ("ADMIN", "Administrateur du système"),
        ("VETO", "Vétérinaire"),
        ("ASSIST", "Assistant / Réception"),
    ]

    def handle(self, *args, **kwargs):
        created_count = 0

        for name, description in self.DEFAULT_ROLES:
            role, created = Role.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"✔ Rôle créé : {name}"))
            else:
                self.stdout.write(self.style.WARNING(f"• Rôle déjà présent : {name}"))

        if created_count == 0:
            self.stdout.write(self.style.SUCCESS("Aucun nouveau rôle — tout était déjà en place."))
        else:
            self.stdout.write(self.style.SUCCESS(f"{created_count} rôle(s) créé(s)."))
