from django.contrib import admin

from .models import Invitation, RequestToJoin


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ('id', 'inviter', 'invitee', 'team', 'created_at', 'is_accepted')
    ordering = ('created_at', )
    # readonly_fields = ('inviter', 'invitee', 'team')


@admin.register(RequestToJoin)
class RequestToJoinAdmin(admin.ModelAdmin):
    list_display = ('id', 'requester', 'team', 'created_at', 'is_accepted')
    # ordering = ('created_at', )
    # readonly_fields = ('reviewers', 'requester', 'team', 'who_reviewed')

