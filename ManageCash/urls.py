from django.urls import path

from . import views

app_name = 'ManageCash'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('cash/add/', views.add_cash_view, name='add_cash'),
    path('cash/<int:pk>/edit/', views.edit_cash_view, name='edit_cash'),
    path('cash/<int:pk>/delete/', views.delete_cash_view, name='delete_cash'),
    path('expense/add/', views.add_expense_view, name='add_expense'),
    path('expense/<int:pk>/edit/', views.edit_expense_view, name='edit_expense'),
    path('expense/<int:pk>/delete/', views.delete_expense_view, name='delete_expense'),
]
