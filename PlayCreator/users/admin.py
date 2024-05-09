from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class UsersAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'number', 'positions', 'birth_date', 'phone_number', 'country', 'city', 'slug')
    list_display_links = ('user', )
    list_editable = ('number', 'positions')
    ordering = ('id', )
    list_filter = ('country', 'city')
    search_fields = ('phone_number', )  # имя, фамилия,
    readonly_fields = ('slug', )
