"""Serializers and validation logic for patients, doctors, and mappings."""
from rest_framework import serializers

from .models import Doctor, Patient, PatientDoctorMapping


class PatientSerializer(serializers.ModelSerializer):
    """Validate and serialize Patient records."""

    class Meta:
        model = Patient
        fields = (
            "id",
            "name",
            "age",
            "gender",
            "phone",
            "address",
            "created_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Patient name cannot be blank.")
        return cleaned

    def validate_age(self, value):
        if value <= 0 or value > 150:
            raise serializers.ValidationError("Age must be between 1 and 150.")
        return value

    def validate_gender(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Gender cannot be blank.")
        return cleaned


class DoctorSerializer(serializers.ModelSerializer):
    """Validate and serialize Doctor records."""

    class Meta:
        model = Doctor
        fields = (
            "id",
            "name",
            "specialization",
            "email",
            "phone",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Doctor name cannot be blank.")
        return cleaned

    def validate_specialization(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Specialization cannot be blank.")
        return cleaned

    def validate_email(self, value):
        normalized = value.strip().lower()
        qs = Doctor.objects.filter(email=normalized)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A doctor with this email already exists.")
        return normalized


class MappingSerializer(serializers.ModelSerializer):
    """Validate and serialize Patient-Doctor assignments."""

    patient_name = serializers.CharField(source="patient.name", read_only=True)
    doctor_name = serializers.CharField(source="doctor.name", read_only=True)
    doctor_specialization = serializers.CharField(
        source="doctor.specialization", read_only=True
    )

    class Meta:
        model = PatientDoctorMapping
        fields = (
            "id",
            "patient",
            "doctor",
            "patient_name",
            "doctor_name",
            "doctor_specialization",
            "assigned_at",
        )
        read_only_fields = ("id", "assigned_at")

    def validate(self, attrs):
        request = self.context.get("request")
        patient = attrs.get("patient")
        doctor = attrs.get("doctor")

        if request and patient.created_by != request.user:
            raise serializers.ValidationError(
                {"patient": "You can only assign doctors to your own patients."}
            )

        if PatientDoctorMapping.objects.filter(patient=patient, doctor=doctor).exists():
            raise serializers.ValidationError(
                "This doctor is already assigned to the selected patient."
            )

        return attrs
