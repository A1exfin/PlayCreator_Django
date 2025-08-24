from django.contrib import admin
from .models import InviteNotification, InvitationAcceptedNotification, InvitationDeclinedNotification, \
    RequestNotification, RequestAcceptedNotificationForReviewers, RequestAcceptedNotificationForRequester, \
    RequestDeclinedNotificationForReviewers, RequestDeclinedNotificationForRequester, \
    KickOutNotificationForKickedUser, KickOutNotificationForTeamManagement, TeamDisbandedNotification, LeaveTeamNotification, \
    NewHeadNotificationForPlayers, NewHeadNotificationForNewHead, AccountDeletedAndKickedFromTeam


@admin.register(InviteNotification)
class InviteNotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'created_at', 'invitation', 'reviewed')
    # list_display_links = ('user',)
    ordering = ('created_at', )
    # readonly_fields = ('recipient', )


@admin.register(InvitationAcceptedNotification)
class InvitationAcceptedNotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'created_at', 'invitation', 'viewed',)
    ordering = ('created_at', )
    # readonly_fields = ('recipient', )


@admin.register(InvitationDeclinedNotification)
class InvitationDeclinedNotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'created_at', 'invitation', 'viewed',)
    ordering = ('created_at',)
    # readonly_fields = ('recipient', )


@admin.register(RequestNotification)
class RequestNotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'created_at', 'request_to_join', 'reviewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipients', )


@admin.register(RequestAcceptedNotificationForReviewers)
class RequestAcceptedNotificationForReviewersAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'created_at', 'request_to_join', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient', )


@admin.register(RequestAcceptedNotificationForRequester)
class RequestAcceptedNotificationForRequesterAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'created_at', 'request_to_join', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient', )


@admin.register(RequestDeclinedNotificationForReviewers)
class RequestDeclinedNotificationForReviewersAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'created_at', 'request_to_join', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient', )


@admin.register(RequestDeclinedNotificationForRequester)
class RequestDeclinedNotificationForRequesterAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'created_at', 'request_to_join', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient', )


@admin.register(KickOutNotificationForKickedUser)
class KickOutNotificationForKickedUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'who_kicked_out', 'team', 'created_at', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient',)


@admin.register(KickOutNotificationForTeamManagement)
class KickOutNotificationForTeamManagementAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'kicked_player', 'who_kicked_out', 'team', 'created_at', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient',)


@admin.register(LeaveTeamNotification)
class LeaveTeamNotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'who_leave', 'team', 'created_at', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient',)


@admin.register(NewHeadNotificationForPlayers)
class NewHeadNotificationForPlayersAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'last_head', 'new_head', 'team', 'created_at', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient',)


@admin.register(NewHeadNotificationForNewHead)
class NewHeadNotificationForNewHeadAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'last_head', 'team', 'created_at', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient',)


@admin.register(TeamDisbandedNotification)
class TeamDisbandedNotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'who_disbanded', 'team_name', 'created_at', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient',)


@admin.register(AccountDeletedAndKickedFromTeam)
class AccountDeletedAndKickedFromTeamAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipient', 'who_delete', 'team', 'created_at', 'viewed')
    # ordering = ('created_at', )
    # readonly_fields = ('recipient',)