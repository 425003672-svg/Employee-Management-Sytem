
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('add/', views.add_employee, name='add_employee'),
    path('edit/<int:id>/', views.edit_employee, name='edit_employee'),
    path('delete/<int:id>/', views.delete_employee, name='delete_employee'),

    path('login/', auth_views.LoginView.as_view(
        template_name='employees/login.html'
    ), name='login'),

    path('logout/', views.logout_view, name='logout'),
]
