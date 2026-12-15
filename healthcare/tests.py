"""End-to-end API tests covering auth, patients, doctors, and mappings."""
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class HealthcareAPITestCase(APITestCase):
    def setUp(self):
        self.register_url = "/api/auth/register/"
        self.login_url = "/api/auth/login/"
        self.user_data = {
            "name": "Alice",
            "email": "alice@example.com",
            "password": "StrongPassword123",
        }

    def _authenticate(self, email="alice@example.com", name="Alice", password="StrongPassword123"):
        self.client.post(
            self.register_url,
            {"name": name, "email": email, "password": password},
            format="json",
        )
        res = self.client.post(
            self.login_url,
            {"email": email, "password": password},
            format="json",
        )
        token = res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return res

    def test_auth_register_and_login(self):
        reg = self.client.post(self.register_url, self.user_data, format="json")
        self.assertEqual(reg.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", reg.data["user"])

        dup = self.client.post(self.register_url, self.user_data, format="json")
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)

        login = self.client.post(
            self.login_url,
            {"email": self.user_data["email"], "password": self.user_data["password"]},
            format="json",
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        self.assertIn("access", login.data)

    def test_unauthenticated_blocked(self):
        res = self.client.get("/api/patients/")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patient_crud_and_user_isolation(self):
        self._authenticate()
        create = self.client.post(
            "/api/patients/",
            {"name": "John Doe", "age": 32, "gender": "Male"},
            format="json",
        )
        self.assertEqual(create.status_code, status.HTTP_201_CREATED)
        patient_id = create.data["id"]

        self.assertEqual(len(self.client.get("/api/patients/").data), 1)
        self.assertEqual(
            self.client.get(f"/api/patients/{patient_id}/").data["name"], "John Doe"
        )

        upd = self.client.put(
            f"/api/patients/{patient_id}/",
            {"name": "John Updated", "age": 33, "gender": "Male"},
            format="json",
        )
        self.assertEqual(upd.status_code, status.HTTP_200_OK)
        self.assertEqual(upd.data["name"], "John Updated")

        # Another user cannot view or delete Alice's patient
        self._authenticate(email="bob@example.com", name="Bob")
        self.assertEqual(len(self.client.get("/api/patients/").data), 0)
        self.assertEqual(
            self.client.get(f"/api/patients/{patient_id}/").status_code,
            status.HTTP_404_NOT_FOUND,
        )

        # Alice deletes her patient
        self._authenticate()
        self.assertEqual(
            self.client.delete(f"/api/patients/{patient_id}/").status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_doctor_crud_and_mappings(self):
        self._authenticate()
        patient_id = self.client.post(
            "/api/patients/",
            {"name": "Jane", "age": 28, "gender": "Female"},
            format="json",
        ).data["id"]

        doc_res = self.client.post(
            "/api/doctors/",
            {
                "name": "Dr. Smith",
                "specialization": "Cardiology",
                "email": "smith@hospital.com",
            },
            format="json",
        )
        self.assertEqual(doc_res.status_code, status.HTTP_201_CREATED)
        doctor_id = doc_res.data["id"]

        self.assertEqual(len(self.client.get("/api/doctors/").data), 1)
        self.assertEqual(
            self.client.put(
                f"/api/doctors/{doctor_id}/",
                {
                    "name": "Dr. Smith Jr",
                    "specialization": "Cardiology",
                    "email": "smith@hospital.com",
                },
                format="json",
            ).status_code,
            status.HTTP_200_OK,
        )

        # Assign doctor to patient
        m_res = self.client.post(
            "/api/mappings/",
            {"patient": patient_id, "doctor": doctor_id},
            format="json",
        )
        self.assertEqual(m_res.status_code, status.HTTP_201_CREATED)
        mapping_id = m_res.data["id"]

        # Duplicate assignment rejected
        dup_m = self.client.post(
            "/api/mappings/",
            {"patient": patient_id, "doctor": doctor_id},
            format="json",
        )
        self.assertEqual(dup_m.status_code, status.HTTP_400_BAD_REQUEST)

        # List all mappings & doctors for patient
        self.assertEqual(len(self.client.get("/api/mappings/").data), 1)
        by_patient = self.client.get(f"/api/mappings/{patient_id}/")
        self.assertEqual(by_patient.status_code, status.HTTP_200_OK)
        self.assertEqual(len(by_patient.data["assigned_doctors"]), 1)

        # Delete mapping by mapping ID, then delete doctor
        self.assertEqual(
            self.client.delete(f"/api/mappings/{mapping_id}/").status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.delete(f"/api/doctors/{doctor_id}/").status_code,
            status.HTTP_204_NO_CONTENT,
        )
