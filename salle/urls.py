from django.urls import path
from . import views

app_name = 'salle'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('tables/', views.TableListView.as_view(), name='table_list'),
    path('tables/plan/', views.TablePlanView.as_view(), name='table_plan'),
    path('tables/<int:pk>/', views.TableDetailView.as_view(), name='table_detail'),
    path('tables/<int:pk>/changer-etat/', views.TableChangeStatusView.as_view(), name='table_change_status'),
    path('tables/<int:pk>/historique/', views.TableHistoryView.as_view(), name='table_history'),
    path('tables/<int:pk>/marquer-propre/', views.MarkTableCleanView.as_view(), name='table_mark_clean'),
    path('nettoyage/', views.CleaningListView.as_view(), name='cleaning_list'),
    path('hors-service/', views.OutOfServiceListView.as_view(), name='out_of_service_list'),
    path('hors-service/ajouter/', views.AddOutOfServiceView.as_view(), name='add_out_of_service'),
    path('tables/ajouter/', views.TableCreateView.as_view(), name='table_create'),
]