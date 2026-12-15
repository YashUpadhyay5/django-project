"""Views for Patient, Doctor, and Patient-Doctor Mapping APIs."""
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Doctor, Patient, PatientDoctorMapping
from .serializers import DoctorSerializer, MappingSerializer, PatientSerializer


class PatientListCreateView(generics.ListCreateAPIView):
    """POST /api/patients/ and GET /api/patients/ (scoped to authenticated user)."""

    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET, PUT, DELETE /api/patients/<id>/ (scoped to authenticated user)."""

    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    lookup_url_kwarg = "id"

    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user)


class DoctorListCreateView(generics.ListCreateAPIView):
    """POST /api/doctors/ and GET /api/doctors/."""

    queryset = Doctor.objects.all().order_by("-created_at")
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]


class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET, PUT, DELETE /api/doctors/<id>/."""

    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]
    lookup_url_kwarg = "id"


class MappingListCreateView(generics.ListCreateAPIView):
    """POST /api/mappings/ and GET /api/mappings/."""

    serializer_class = MappingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            PatientDoctorMapping.objects.select_related("patient", "doctor")
            .filter(patient__created_by=self.request.user)
            .order_by("-assigned_at")
        )


class MappingDetailView(APIView):
    """GET /api/mappings/<patient_id>/ and DELETE /api/mappings/<id>/."""

    permission_classes = [IsAuthenticated]

    def get(self, request, id):
        """Return all doctors assigned to the patient identified by <id>."""
        patient = get_object_or_404(Patient, id=id, created_by=request.user)
        mappings = PatientDoctorMapping.objects.select_related("doctor").filter(
            patient=patient
        )
        assigned_doctors = [
            {
                "mapping_id": mapping.id,
                "doctor": DoctorSerializer(mapping.doctor).data,
                "assigned_at": mapping.assigned_at,
            }
            for mapping in mappings
        ]
        return Response(
            {
                "patient_id": patient.id,
                "patient_name": patient.name,
                "assigned_doctors": assigned_doctors,
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request, id):
        """Remove a doctor from a patient by mapping primary key <id>."""
        mapping = get_object_or_404(
            PatientDoctorMapping, id=id, patient__created_by=request.user
        )
        mapping.delete()
        return Response(
            {"message": "Doctor removed from patient successfully."},
            status=status.HTTP_200_OK,
        )
