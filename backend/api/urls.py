from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
   path("dossier/search/", views.search_dossiers, name="search_dossiers"),
   path("dossier/<str:ident>/", views.consulter_dossier, name="consulter_dossier"),
   path(
       "dossier/<str:ident>/consultation/",
       views.ajouter_consultation,
       name="creer_consultation_pour_patient",
   ),
   path("proprietaires/search/", views.search_proprietaires, name="search_proprietaires"),

   path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
   path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

   path("admin/users/", views.admin_create_user, name="admin_create_user"),
   path("admin/users/<int:pk>/", views.admin_delete_user, name="admin_delete_user"),
]
