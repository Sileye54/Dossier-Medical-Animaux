from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
   path("dossier/search/", views.search_dossiers, name="search_dossiers"),
   path("proprietaires/search/", views.search_proprietaires, name="search_proprietaires"),
   path("dossiers/", views.list_dossiers, name="list_dossiers"),
   path("dossier/<str:ident>/", views.consulter_dossier, name="consulter_dossier"),
   path(
       "dossier/<str:ident>/consultation/",
       views.ajouter_consultation,
       name="creer_consultation_pour_patient",
   ),
   path("auth/me/", views.auth_me, name="auth_me"),

   path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
   path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
   path("auth/change-password/", views.change_password, name="change_password"),

   path("admin/users/", views.admin_users, name="admin_users"),
   path("admin/users/<int:pk>/", views.admin_user_detail, name="admin_user_detail"),
]
