from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),  # ← ajoute cette ligne
    # Root URL: render the homepage template
    path('', TemplateView.as_view(template_name='dosmedan/index.html'), name='home'),
]
