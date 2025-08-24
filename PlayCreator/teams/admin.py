from django.contrib import admin
from .models import Team, UserTeamMembership


class UserTeamStatusInline(admin.TabularInline):
    model = UserTeamMembership
    extra = 1


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    inlines = [UserTeamStatusInline]
    # fields = ('team_name', 'team_logo', 'team_type', 'team_info', 'country', 'city', 'slug')
    list_display = ('id', 'name', 'created_at', 'country', 'city', 'slug')
    list_display_links = ('name', )
    # list_editable = ('type', 'country', 'city')
    ordering = ('id', )
    # list_filter = ('country', 'city')
    search_fields = ('name', )
    # readonly_fields = ('slug', )