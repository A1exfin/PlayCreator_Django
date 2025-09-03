from django.urls import path, include, re_path

from rest_framework.routers import DefaultRouter
from djoser.views import UserViewSet

from .views import PlaybooksViewSet, CurrentUserTeamsWithPlaybooksView

router = DefaultRouter()
router.register('playbooks', PlaybooksViewSet, basename='playbooks')
router.register('teams', CurrentUserTeamsWithPlaybooksView, basename='teams')

urlpatterns = [
    path('', include(router.urls)),
    # path('auth/', include('rest_framework.urls')),
    path('users/me', UserViewSet.as_view({'get': 'me'}), name='me'),
    re_path(r'^auth/', include('djoser.urls.authtoken')),
]
