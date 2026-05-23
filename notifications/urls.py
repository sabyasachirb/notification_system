from django.urls import path
from . import views

urlpatterns = [
    path('', views.NotificationListCreateView.as_view(), name='notification-list-create'),
    path('<uuid:pk>/', views.NotificationDetailView.as_view(), name='notification-detail'),
    path('<uuid:pk>/retry/', views.NotificationRetryView.as_view(), name='notification-retry'),
    path('<uuid:pk>/cancel/', views.NotificationCancelView.as_view(), name='notification-cancel'),
]