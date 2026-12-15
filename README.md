# Healthcare Backend

RESTful backend for user authentication, patient and doctor management, and patient-doctor assignments built with Django, Django REST Framework, PostgreSQL, and JWT (`djangorestframework-simplejwt`).

## Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS / Linux:
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables:
   Copy `.env.example` to `.env` and fill in your `SECRET_KEY` and PostgreSQL credentials (`DATABASE_URL` or `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`).

4. Run migrations and start the server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register a new user (`name`, `email`, `password`)
- `POST /api/auth/login/` - Log in and get `access` and `refresh` JWT tokens

Include `Authorization: Bearer <access_token>` in the header for all endpoints below.

### Patients
- `POST /api/patients/` - Add a new patient
- `GET /api/patients/` - List all patients created by the authenticated user
- `GET /api/patients/<id>/` - Get details of a specific patient
- `PUT /api/patients/<id>/` - Update patient details
- `DELETE /api/patients/<id>/` - Delete a patient record

### Doctors
- `POST /api/doctors/` - Add a new doctor
- `GET /api/doctors/` - List all doctors
- `GET /api/doctors/<id>/` - Get details of a specific doctor
- `PUT /api/doctors/<id>/` - Update doctor details
- `DELETE /api/doctors/<id>/` - Delete a doctor record

### Patient-Doctor Mappings
- `POST /api/mappings/` - Assign a doctor to a patient (`patient`, `doctor`)
- `GET /api/mappings/` - List all patient-doctor mappings
- `GET /api/mappings/<patient_id>/` - Get all doctors assigned to a specific patient
- `DELETE /api/mappings/<id>/` - Remove a doctor from a patient
