from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import NewsPostCreateView, NewsPostView, NewsPostsListView

urlpatterns = [
    path('', NewsPostsListView.as_view(), name='news_list'),
    path('<int:pk>/', NewsPostView.as_view(), name='news_post'),
    path('create/', NewsPostCreateView.as_view(), name='news_post_create'),
]