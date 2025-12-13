# backend/comptes/middleware.py

from django.http import JsonResponse
from django.urls import resolve

from rest_framework_simplejwt.authentication import JWTAuthentication  # ⬅️ important

jwt_auth = JWTAuthentication()


ROUTE_PERMISSIONS = {
    "ajouter_consultation": {
        "ANY": ["VETO", "ADMIN"],
    },
    "ajouter_prescription": {
        "ANY": ["VETO"],  # seulement vétérinaire
    },
    "rechercher_dossiers": {
        "ANY": ["ASSISTANT", "VETO", "ADMIN"],
    },
    "consulter_dossier": {
        "GET": ["ASSISTANT", "VETO", "ADMIN"],  # lecture
        "PUT": ["VETO", "ADMIN"],               # modif
    },
}

PUBLIC_PATH_PREFIXES = (
    "/admin/",
    "/static/",
    "/api/login",
    "/api/auth/login",
    "/api/auth/token/",   #  on laisse passer login JWT
    "/api/auth/me/",      #  on laisse passer profil
)


def _path_is_public(path: str) -> bool:
    for prefix in PUBLIC_PATH_PREFIXES:
        if path.startswith(prefix):
            return True
    return False


# CORRECTION dans comptes/middleware.py
def _get_user_roles_codes(user):
    if not user or not user.is_authenticated:
        return []
    try:
        return list(user.roles.values_list("code", flat=True))
    except (ValueError, AttributeError):
        return []  # Retourne liste vide en cas d'erreur


class RolePermissionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info

        # 1) URLs publiques
        if _path_is_public(path):
            return self.get_response(request)

        # ✨ 1bis) Essayer de résoudre l'utilisateur via JWT si anonyme
        user = getattr(request, "user", None)
        if user is None or not user.is_authenticated:
            try:
                auth_result = jwt_auth.authenticate(request)
            except Exception:
                auth_result = None

            if auth_result is not None:
                user, token = auth_result
                request.user = user
                print("✅ [JWT AUTH] utilisateur identifié via token :", user)

        # 2) Résoudre la vue
        try:
            resolver_match = resolve(path)
        except Exception:
            return self.get_response(request)

        view_name = resolver_match.url_name
        method = request.method.upper()


        rules_for_view = ROUTE_PERMISSIONS.get(view_name)
        if not rules_for_view:
            return self.get_response(request)

        allowed_roles = []
        if method in rules_for_view:
            allowed_roles = rules_for_view[method]
        elif "ANY" in rules_for_view:
            allowed_roles = rules_for_view["ANY"]

        if not allowed_roles:
            return self.get_response(request)

        user = getattr(request, "user", None)
        if user is None or not user.is_authenticated:
            return JsonResponse({"error": "Authentification requise"}, status=401)

        if user.is_superuser:
            return self.get_response(request)

        user_role_codes = _get_user_roles_codes(user)

        if not set(user_role_codes) & set(allowed_roles):
            return JsonResponse(
                {
                    "error": "Accès refusé",
                    "details": {
                        "view": view_name,
                        "method": method,
                        "allowed_roles": allowed_roles,
                        "user_roles": user_role_codes,
                    },
                },
                status=403,
            )

        return self.get_response(request)
