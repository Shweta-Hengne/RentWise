from django.urls import path
from . import views

urlpatterns = [
    path('',views.home, name='home'),
    path('register/',views.register_view, name='register'),
    path('login/',views.login_view, name='login'),
    path('logout/',views.logout_view, name='logout'),
    path('dashboard/',views.dashboard, name='dashboard'),
    path('properties/',views.property_list, name='property_list'),
    path('properties/<int:pk>/',views.property_detail, name='property_detail'),
    path('properties/add/',views.add_property, name='add_property'),
    path('properties/<int:pk>/edit/',views.edit_property, name='edit_property'),
    path('properties/<int:pk>/delete/',views.delete_property, name='delete_property'),
    path('properties/<int:pk>/apply/', views.apply_for_property, name='apply_for_property'),
    path('applications/', views.application_list, name='application_list'),
    path('applications/<int:pk>/update-status/',views.update_application_status,name='update_application_status'),
]