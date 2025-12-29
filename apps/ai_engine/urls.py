"""
URL configuration for AI engine app.
"""

from django.urls import path, include
from . import views

app_name = 'ai_engine'

urlpatterns = [
    # OCR Processing
    path('ocr/process/', views.ProcessReceiptView.as_view(), name='process_receipt'),
    path('ocr/results/<str:ocr_id>/', views.OCRResultView.as_view(), name='ocr_result'),
    
    # AI Categorization
    path('categorize/', views.CategorizationView.as_view(), name='categorize'),
    path('categorize/feedback/', views.CategorizationFeedbackView.as_view(), name='categorization_feedback'),
    
    # Insights and Patterns
    path('insights/', views.InsightsView.as_view(), name='insights'),
    path('patterns/', views.SpendingPatternsView.as_view(), name='spending_patterns'),
    path('predictions/', views.BudgetPredictionsView.as_view(), name='budget_predictions'),
    
    # API endpoints
    path('api/', include('apps.ai_engine.api_urls')),
]