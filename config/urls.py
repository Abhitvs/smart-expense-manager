"""
URL configuration for smart_expense_manager project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
    path('accounts/', include('apps.accounts.urls')),
    path('dashboard/', include('apps.expenses.urls')),
    path('ai/', include('apps.ai_engine.urls')),
    path('splitting/', include('apps.splitting.urls')),
    path('analytics/', include('apps.analytics.urls')),
    path('api/', include('apps.core.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Admin site customization
admin.site.site_header = "Smart Expense Manager Admin"
admin.site.site_title = "SEM Admin"
admin.site.index_title = "Welcome to Smart Expense Manager Administration"