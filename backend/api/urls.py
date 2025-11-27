from django.urls import path
from . import views

urlpatterns = [
   path("dossier/search/", views.search_dossiers, name="search_dossiers"),
   path("dossier/<str:ident>/", views.consulter_dossier, name="consulter_dossier"),
   path("dossier/<str:ident>/consultation/", views.ajouter_consultation, name="creer_consultation_pour_patient"),   
   path("proprietaires/search/", views.search_proprietaires, name="search_proprietaires"),
]
