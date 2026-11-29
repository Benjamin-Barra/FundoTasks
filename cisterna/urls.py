from django.urls import path
from . import views


app_name = "cisterna"


urlpatterns = [
    path("lecturas/", views.api_lecturas, name="api_lecturas"),
]