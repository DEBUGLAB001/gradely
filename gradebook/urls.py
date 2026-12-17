from django.urls import path

from . import views

app_name = 'gradebook'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.index, name='index'),
    path('students/<int:student_id>/', views.student_detail, name='student_detail'),
    path('enroll/', views.enroll, name='enroll'),
]
