from django.contrib import admin
from .models import Playbook, PlaybookAccessSettings, Scheme, Player, Action, ActionLine, FinalAction,\
    Figure, Label, PencilLine
from django.utils.translation import gettext as _


class PlaybookSettingsAdmin(admin.StackedInline):
    model = PlaybookAccessSettings
    verbose_name = _('Настройки Плейбука')
    verbose_name_plural = _('Настройки Плейбука')
    can_delete = False


@admin.register(Playbook)
class PlaybookAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'playbook_type', 'info', 'created_at', 'updated_at', 'team')
    list_display_links = ('name',)
    # list_editable = ('type', )
    ordering = ('id', )
    readonly_fields = ('uuid', )
    inlines = (PlaybookSettingsAdmin, )


@admin.register(Scheme)
class SchemeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', )
    list_display_links = ('name',)
    # list_editable = ('type', )
    ordering = ('id', )
    readonly_fields = ('uuid', )


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('id', 'team_type', 'position', 'text', 'scheme', )
    list_display_links = ('id', )
    # list_editable = ('type', )
    ordering = ('id', )
    readonly_fields = ('uuid', )


@admin.register(Action)
class ActionAdmin(admin.ModelAdmin):
    list_display = ('id', 'player', )
    list_display_links = ('id', )
    # list_editable = ('type', )
    ordering = ('id', )
    readonly_fields = ('uuid', )


@admin.register(ActionLine)
class ActionLineAdmin(admin.ModelAdmin):
    list_display = ('id', 'line_type', 'thickness', 'color', 'action')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    readonly_fields = ('uuid', )


@admin.register(FinalAction)
class FinalActionAdmin(admin.ModelAdmin):
    list_display = ('id', 'action_type', 'angle', 'line_thickness', 'color', 'action')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    readonly_fields = ('uuid', )


@admin.register(Figure)
class FigureAdmin(admin.ModelAdmin):
    list_display = ('id', 'border', 'fill', 'border_thickness', 'scheme')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    readonly_fields = ('uuid', )


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'font_type', 'font_size', 'font_bold', 'font_italic', 'font_underline', 'scheme')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    readonly_fields = ('uuid', )


@admin.register(PencilLine)
class PencilLineAdmin(admin.ModelAdmin):
    list_display = ('id', 'thickness', 'color', 'scheme')
    list_display_links = ('id',)
    # list_editable = ('type', )
    ordering = ('id',)
    readonly_fields = ('uuid', )


