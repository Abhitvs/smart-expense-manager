"""
API views for expenses app.
"""

from rest_framework.views import APIView
from rest_framework.response import Response


class ExpenseListAPIView(APIView):
    def get(self, request):
        return Response({'message': 'Expense API endpoint'})


class CategoryListAPIView(APIView):
    def get(self, request):
        return Response({'message': 'Category API endpoint'})