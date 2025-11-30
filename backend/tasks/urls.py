from django.urls import path
from . import views

urlpatterns = [
    path('analyze/', views.TaskAnalyzeView.as_view(), name='task-analyze'),
    path('suggest/', views.TaskSuggestView.as_view(), name='task-suggest'),
    path('health/', views.HealthCheckView.as_view(), name='health-check'),
]