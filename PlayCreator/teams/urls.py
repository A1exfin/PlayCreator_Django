from django.urls import path
from .views import TeamsListView, TeamProfileView, TeamCreateView, TeamDeleteViewStatus, TeamEditView


urlpatterns = [
    path('', TeamsListView.as_view(), name='teams_list'),
    path('team_profile/<slug:team_slug>', TeamProfileView.as_view(), name='team_profile'),
    path('create_team', TeamCreateView.as_view(), name='team_create'),
    path('delete_team/<slug:team_slug>', TeamDeleteViewStatus.as_view(), name='team_delete'),
    path('team_profile/edit/<slug:team_slug>', TeamEditView.as_view(), name='team_edit'),
]