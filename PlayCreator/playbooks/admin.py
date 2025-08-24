from django.contrib import admin
from .models import Playbook, PlaybookAccessSettings, Scheme, Player, Line, FinalActionArrow, FinalActionLine,\
    Ellipse, Rectangle, Label, PencilLine
from django.utils.translation import gettext as _


class PlaybookSettingsAdmin(admin.StackedInline):
    model = PlaybookAccessSettings
    verbose_name = _('Настройки Плейбука')
    verbose_name_plural = _('Настройки Плейбука')
    can_delete = False


@admin.register(Playbook)
class PlaybookAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'type', 'created_at', 'updated_at', 'team')
    list_display_links = ('name',)
    # list_editable = ('type', )
    ordering = ('id', )
    # readonly_fields = ('recipient', )
    inlines = (PlaybookSettingsAdmin, )


@admin.register(Scheme)
class SchemeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', )
    list_display_links = ('name',)
    # list_editable = ('type', )
    ordering = ('id', )
    # readonly_fields = ('recipient', )


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('id', 'type', 'player_position', 'text', 'scheme')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id', )
    # readonly_fields = ('recipient', )


@admin.register(Line)
class LineAdmin(admin.ModelAdmin):
    list_display = ('id', 'action_type', 'thickness', 'player')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    # readonly_fields = ('recipient', )


@admin.register(FinalActionArrow)
class FinalActionArrowAdmin(admin.ModelAdmin):
    list_display = ('id', 'action_type', 'angle', 'line_thickness', 'player')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    # readonly_fields = ('recipient', )


@admin.register(FinalActionLine)
class FinalActionLineAdmin(admin.ModelAdmin):
    list_display = ('id', 'action_type', 'angle', 'line_thickness', 'player')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    # readonly_fields = ('recipient', )


@admin.register(Ellipse)
class EllipseAdmin(admin.ModelAdmin):
    list_display = ('id', 'border', 'fill', 'border_thickness', 'scheme')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    # readonly_fields = ('recipient', )


@admin.register(Rectangle)
class RectangleAdmin(admin.ModelAdmin):
    list_display = ('id', 'border', 'fill', 'border_thickness', 'scheme')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    # readonly_fields = ('recipient', )


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'font_type', 'font_size', 'font_bold', 'font_italic', 'font_underline', 'scheme')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    # readonly_fields = ('recipient', )


@admin.register(PencilLine)
class PencilLineAdmin(admin.ModelAdmin):
    list_display = ('id', 'thickness', 'color', 'scheme')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    # readonly_fields = ('recipient', )


