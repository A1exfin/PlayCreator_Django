from django.urls import path, include

from rest_framework.routers import DefaultRouter

from .views import PlaybooksViewSet, CurrentUserTeamsWithPlaybooksView

router = DefaultRouter()
router.register('playbooks', PlaybooksViewSet, basename='playbooks')
router.register('teams', CurrentUserTeamsWithPlaybooksView, basename='teams')

urlpatterns = [
    path('v1/', include(router.urls)),
    path('v1/auth', include('rest_framework.urls')),
]
