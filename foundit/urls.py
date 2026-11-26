"""
URL configuration for foundit project.
Campus Lost and Found Platform with Ownership Verification and Custody Chain.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('items.urls')),
    path('accounts/', include('accounts.urls')),
    path('custody/', include('custody.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
