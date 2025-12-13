from django.core.management.base import BaseCommand
from comptes.models import Role


# Rôles par défaut que tu veux dans la BDD
DEFAULT_ROLES = [
    # code,       nom lisible,                     description
    ("ADMIN",     "Administrateur",               "Accès complet à l'application."),
    ("VETO",      "Vétérinaire",                  "Gère les dossiers médicaux et consultations."),
    ("ASSISTANT", "Assistant",                    "Aide à la gestion des dossiers et rendez-vous."),
    ("RECEPTION", "Réceptionniste",               "Gère l'accueil et la prise de rendez-vous."),
]


class Command(BaseCommand):
    help = "Crée les rôles par défaut (ADMIN, VETO, ASSISTANT, RECEPTION) s'ils n'existent pas."

    def handle(self, *args, **options):
        created_count = 0

        for code, nom, description in DEFAULT_ROLES:
            # get_or_create sur le champ 'code' (unique)
            obj, created = Role.objects.get_or_create(
                code=code,
                defaults={
                    "nom": nom,
                    "description": description,
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(
                    f"Rôle créé : {code} — {nom}"
                ))
                created_count += 1
            else:
                self.stdout.write(
                    f"Rôle déjà existant : {code} — {obj.nom}"
                )

        if created_count == 0:
            self.stdout.write(self.style.WARNING(
                "Aucun nouveau rôle créé (tous existaient déjà)."
            ))
        else:
            self.stdout.write(self.style.SUCCESS(
                f"{created_count} rôle(s) créé(s) avec succès."
            ))
