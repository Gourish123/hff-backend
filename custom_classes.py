
from rest_framework_simplejwt.exceptions import  InvalidToken
from rest_framework import status





class CustomizeError():
    def handle_exception(self, exc):
        # Override handle_exception to customize exception handling
        response = super().handle_exception(exc)

        if isinstance(exc, InvalidToken):
            response.data = {
                'status': 3,
                'message': 'Token is invalid or expired',
            }
            response.status_code = status.HTTP_200_OK

        return response