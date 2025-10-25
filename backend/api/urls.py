from django.urls import path
from . import views

urlpatterns = [
    path('creer_dossier/', views.creer_dossier),
    path('dossier/<int:dossier_id>/', views.consulter_dossier),
]
