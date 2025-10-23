from django.urls import path
from . import views

urlpatterns = [
    path('creer_dossier/', views.creer_dossier),
    path('ajouter_consultation/', views.ajouter_consultation),
    path('dossier/<int:dossier_id>/', views.consulter_dossier),
]
