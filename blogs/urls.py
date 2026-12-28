
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),

    path('dashboard/', views.dashboard_view, name='dashboard'),

    path('create/', views.create_blog_view, name='create_blog'),

    path('edit/<int:blog_id>/', views.edit_blog_view,
         name='edit_blog'),

    path('delete/<int:blog_id>/', views.delete_blog_view,
         name='delete_blog'),

    path('blog/<int:blog_id>/', views.blog_detail_view,
         name='blog_detail'),

    # Like and Unlike
    path('like/<int:blog_id>/', views.toggle_like_view,
         name='toggle_like'),
     # Bookmark and Unbookmark
     path(
    'bookmark/<int:blog_id>/',
    views.toggle_bookmark_view,
    name='toggle_bookmark'
),
path(
    'my-bookmarks/',
    views.my_bookmarks_view,
    name='my_bookmarks'
),
path('blog/<int:blog_id>/comment/add/', views.add_comment_view, name='add_comment'),
path('comment/<int:comment_id>/delete/', views.delete_comment_view, name='delete_comment'),
path('author/<str:username>/', views.author_profile_view, name='author_profile'),
path('notifications/', views.notification_list_view, name='notifications'),
]
