from django.urls import path
from .views import LoadNotificationsListView, AcceptInvitationView, DeclineInvitationView, AcceptJoinRequestView, DeclineJoinRequestView,\
    ReviewInfoNotification


urlpatterns = [
    path('load_notifications/', LoadNotificationsListView.as_view(), name='load_notifications'),
    path('accept_invite/<slug:team_slug>/<slug:profile_slug>', AcceptInvitationView.as_view(), name='accept_invite'),
    path('decline_invite/<slug:team_slug>/<slug:profile_slug>', DeclineInvitationView.as_view(), name='decline_invite'),
    path('accept_request/<slug:team_slug>/<slug:profile_slug>', AcceptJoinRequestView.as_view(), name='accept_request'),
    path('decline_request/<slug:team_slug>/<slug:profile_slug>', DeclineJoinRequestView.as_view(), name='decline_request'),
    path('review_info_notification/<int:notification_id>', ReviewInfoNotification.as_view(), name='review_info_notification'),
]