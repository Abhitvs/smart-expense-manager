"""
API views for splitting app.
"""

from rest_framework.views import APIView
from rest_framework.response import Response


class SplitAPIView(APIView):
    def get(self, request):
        return Response({'message': 'Split API endpoint'})