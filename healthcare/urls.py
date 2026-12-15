"""URL routes for patients, doctors, and patient-doctor mappings."""
from django.urls import path

from .views import (
    DoctorDetailView,
    DoctorListCreateView,
    MappingDetailView,
    MappingListCreateView,
    PatientDetailView,
    PatientListCreateView,
)

urlpatterns = [
    path("patients/", PatientListCreateView.as_view(), name="patient-list-create"),
    path("patients/<int:id>/", PatientDetailView.as_view(), name="patient-detail"),
    path("doctors/", DoctorListCreateView.as_view(), name="doctor-list-create"),
    path("doctors/<int:id>/", DoctorDetailView.as_view(), name="doctor-detail"),
    path("mappings/", MappingListCreateView.as_view(), name="mapping-list-create"),
    path("mappings/<int:id>/", MappingDetailView.as_view(), name="mapping-detail"),
]
