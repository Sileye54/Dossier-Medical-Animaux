from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .serializers import DossierCreateSerializer

class CreateDossierView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = DossierCreateSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": ser.errors}, status=status.HTTP_400_BAD_REQUEST)
        result = ser.save()
        return Response(result, status=status.HTTP_201_CREATED)
