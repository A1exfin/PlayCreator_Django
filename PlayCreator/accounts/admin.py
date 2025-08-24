from django.contrib import admin

from .models import Profile, ProfilePrivacySettings


@admin.register(Profile)
class ProfilesAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'birth_date', 'phone_number', 'country', 'city', 'slug')
    # list_display = ('id', 'user', 'birth_date', 'phone_number', 'country', 'city', 'slug')
    list_display_links = ('user', )
    ordering = ('id', )
    # list_filter = ('country', 'city')
    search_fields = ('phone_number', )  # имя, фамилия,
    readonly_fields = ('slug', )


@admin.register(ProfilePrivacySettings)
class PrivacySettings(admin.ModelAdmin):
    list_display = ('id', 'profile', 'email_visibility', 'phone_number_visibility', 'birth_date_visibility')
    # list_display = ('id', 'user', 'birth_date', 'phone_number', 'country', 'city', 'slug', 'deleted')
    # list_display_links = ('user', )
    ordering = ('id', )
    # list_editable = ('email_visibility', 'phone_number_visibility', 'birth_date_visibility')
    # list_filter = ('country', 'city')
    # search_fields = ('phone_number', )  # имя, фамилия,
    # readonly_fields = ('slug', )

