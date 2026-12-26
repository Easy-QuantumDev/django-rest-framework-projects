from django.urls import path
from .views import TaskListCreateAPIView,TaskDetailApiView

urlpatterns = [
    path("tasks/",TaskListCreateAPIView.as_view(),name='api-tasks'),
    path('tasks/<int:pk>/',TaskDetailApiView.as_view(),name='api-task-detail'),

]