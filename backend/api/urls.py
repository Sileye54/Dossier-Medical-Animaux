from django.urls import path
from . import views
from .views import consulter_dossier

urlpatterns = [
   path("dossier/<str:ident>/", consulter_dossier, name="consulter_dossier"),
]

