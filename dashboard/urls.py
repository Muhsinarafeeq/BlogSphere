
from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),

    path('approve/<int:blog_id>/', views.approve_blog,
         name='approve_blog'),

    path('reject/<int:blog_id>/', views.reject_blog,
         name='reject_blog'),

    path('delete/<int:blog_id>/', views.delete_blog,
         name='delete_blog'),
]
