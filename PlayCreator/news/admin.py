from django.contrib import admin
from .models import NewsPost


@admin.register(NewsPost)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'content', 'created_at', 'updated_at', 'is_published')
    list_display_links = ('title', )
    list_editable = ('is_published', )
    ordering = ('created_at', )
    search_fields = ('title', )
    readonly_fields = ('updated_at', 'created_at')
