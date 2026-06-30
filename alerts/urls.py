from django.urls import path
from .views import alerts_view, delete_alert

urlpatterns = [
    path("", alerts_view, name="alerts"),
    path("<int:alert_id>/", delete_alert, name="delete-alert"),
]
