from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import DossierCreateSerializer

class CreateDossierView(APIView):
    def post(self, request):
        ser = DossierCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        result = ser.save()
        return Response(result, status=status.HTTP_201_CREATED)
