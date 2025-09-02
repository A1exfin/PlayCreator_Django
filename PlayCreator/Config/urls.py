"""
URL configuration for Config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.i18n import JavaScriptCatalog
from django.views.static import serve
from django.urls import re_path

from general_resources.views import to_many_requests_view, app

handler429 = to_many_requests_view

urlpatterns = [
    path('admin/', admin.site.urls, name='admin'),
    path('captcha/', include('captcha.urls')),
    path('select2/', include("django_select2.urls")),
    path('jsi18n/', JavaScriptCatalog.as_view(), name='javascript-catalog'),

    path('', app, name='app'),
    path('news/', include('news.urls')),
    path('accounts/', include('accounts.urls', namespace='accounts')), # Порядок ВАЖЕН для того что бы отрабатывали кастомные представления
    path('accounts/', include('allauth.urls')),  # Порядок ВАЖЕН для того что бы отрабатывали кастомные представления
    path('teams/', include('teams.urls')),
    path('interaction_with_team/', include('interaction_with_team.urls')),
    path('notifications/', include('notifications.urls')),

    path('api/desktop/v1/', include('desktop_app_API.urls')),
]

admin.site.site_header = 'Администрирование сайта PlayCreator'

if settings.DEBUG:
    import debug_toolbar
    import mimetypes
    mimetypes.add_type('application/javascript', '.js', True)
    urlpatterns += [
        path('__debug__/', include(debug_toolbar.urls)),
    ]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


if not settings.DEBUG:
    urlpatterns += [
        re_path(r'^static/(?P<path>.*)$', serve, {'document_root': settings.STATIC_ROOT}),
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]