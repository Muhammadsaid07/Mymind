from django.urls import path
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Auth
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Profile
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.profile_detail, name='profile_detail'),
    
    # Posts
    path('posts/', views.post_list, name='post_list'),
    path('posts/create/', views.post_create, name='post_create'),
    path('posts/<int:pk>/', views.post_detail, name='post_detail'),
    path('posts/<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('posts/<int:pk>/upvote/', views.upvote_post, name='upvote_post'),
    path('posts/<int:pk>/downvote/', views.downvote_post, name='downvote_post'),
    path('posts/<int:pk>/delete/', views.post_delete, name='post_delete'),  # <-- Added delete

    # Categories & Tags
    path('category/<int:pk>/', views.category_posts, name='category_posts'),
    path('tag/<int:pk>/', views.tag_posts, name='tag_posts'),
]
