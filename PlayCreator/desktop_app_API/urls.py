from django.urls import path, include, re_path

from rest_framework.routers import DefaultRouter

from .views import PlaybooksViewSet, CurrentUserTeamsWithPlaybooksView

router = DefaultRouter()
router.register('playbooks', PlaybooksViewSet, basename='playbooks')
router.register('teams', CurrentUserTeamsWithPlaybooksView, basename='teams')

urlpatterns = [
    path('', include(router.urls)),
    # path('v1/auth', include('rest_framework.urls')),
    re_path(r'^auth/', include('djoser.urls')),
    re_path(r'^auth/', include('djoser.urls.authtoken')),
]
