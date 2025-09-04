from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import BasePermission
from .models import TutorProfile
from .serializers import TutorProfileSerializer
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.models import User

class IsOwnerOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True  # Allow GET for anyone
        if not request.user.is_authenticated:
            return False  # Require login for PUT/DELETE
        return request.user == obj.user or request.user.is_staff  # Owner or admin only

class TutorProfileList(generics.ListAPIView):
    queryset = TutorProfile.objects.all().order_by('-is_verified')
    serializer_class = TutorProfileSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = {
        'city_or_town': ['exact', 'icontains'],
        'min_price_per_hour': ['lte', 'gte'],
        'subjects': ['icontains'],
    }

class TutorProfileDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = TutorProfile.objects.all()
    serializer_class = TutorProfileSerializer
    permission_classes = [IsOwnerOrAdmin]

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response({"message": "Updated successfully", "data": serializer.data}, status=200)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({"message": "Deleted successfully"}, status=200)

class ContactTutor(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        return Response({'message': 'Contact request sent'})