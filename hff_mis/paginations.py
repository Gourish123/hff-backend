from rest_framework.pagination import PageNumberPagination
from django.conf import settings

class CustomPagination(PageNumberPagination):
    page_size = 5  # Number of items per page
    page_size = getattr(settings, 'WEB_API_PAGINATION_PER_PAGE', 5)
    page_size_query_param = 'page_size'
    max_page_size = 100  # Maximum number of items per page