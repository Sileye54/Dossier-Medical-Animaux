from django.urls import path
from .views import CreateDossierView

urlpatterns = [
    path("dossier/", CreateDossierView.as_view(), name="creer-dossier"),
]
