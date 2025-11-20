from django.urls import path
from . import views

urlpatterns = [
   path("dossier/<str:ident>/", views.consulter_dossier, name="consulter_dossier"),
   path("ajouter_consultation/", views.ajouter_consultation, name="ajouter_consultation"),
   path("ajouter_prescription/", views.ajouter_prescription, name="ajouter_prescription"),

]

