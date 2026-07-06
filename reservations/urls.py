from django.urls import path
from . import views

app_name = 'reservations'

urlpatterns = [
    path('', views.ReservationListView.as_view(), name='reservation_list'),
    path('nouvelle/', views.ReservationCreateView.as_view(), name='reservation_create'),
]