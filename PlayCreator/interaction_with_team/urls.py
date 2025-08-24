from django.urls import path
from .views import InviteUserView, RequestToJoinView, KickOutPlayerView, LeaveTeamView, EditPlayerInfoView


urlpatterns = [
    path('invite_user/<slug:team_slug>/<slug:profile_slug>', InviteUserView.as_view(), name='invite_user'),
    path('request_to_team/<slug:team_slug>/<slug:profile_slug>', RequestToJoinView.as_view(), name='request_to_team'),
    path('leave_team/<slug:team_slug>/<slug:profile_slug>', LeaveTeamView.as_view(), name='leave_team'),
    path('kick_out/<slug:team_slug>/<slug:profile_slug>', KickOutPlayerView.as_view(), name='kick_out_player'),
    path('edit_player_info/<slug:team_slug>/<slug:profile_slug>', EditPlayerInfoView.as_view(), name='edit_player_info'),
]