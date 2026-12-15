"""Custom DRF exception handler for uniform JSON error responses."""
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF error responses in a consistent JSON structure."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    response.data = {
        "error": True,
        "status_code": response.status_code,
        "details": response.data,
    }
    return response
