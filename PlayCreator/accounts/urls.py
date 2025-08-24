from django.urls import path, re_path
from django.views.defaults import page_not_found
from .views import CustomLoginView, CustomSignupView, SendPasswordResetEmailView, ResetPasswordView, \
    SendRestoreAccountEmailView, RestoreAccountView,\
    UsersListView, UserProfileView, UserProfileEditView, CustomPasswordEditView, UserEditPrivacySettingsView, \
    CustomEmailManagementView,CustomConfirmEmailView, DeleteAccountView


app_name = 'accounts'

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='account_login'),
    path('signup/', CustomSignupView.as_view(), name='account_signup'),
    path('password/reset/', SendPasswordResetEmailView.as_view(), name='account_reset_password'),
    path('password/change/', CustomPasswordEditView.as_view(), name='account_change_password'),
    path('email/', CustomEmailManagementView.as_view(), name='account_email'),
    re_path(r"^confirm-email/(?P<key>[-:\w]+)/$", CustomConfirmEmailView.as_view(),name="account_confirm_email",),
    re_path(r'^password/reset/key/(?P<uidb36>[0-9A-Za-z]+)-(?P<key>.+)/$', ResetPasswordView.as_view(), name='account_reset_password_from_key'),
    path('password/reset/key/done/', page_not_found, {'exception': None}, name='account_reset_password_from_key_done'),
    # path('<str:provider>/login/', SocialLoginAjaxView.as_view(), name='social_login'),

    path('', UsersListView.as_view(), name='profiles'),
    path('profile/<slug:profile_slug>', UserProfileView.as_view(), name='profile'),
    path('profile/edit/<slug:profile_slug>', UserProfileEditView.as_view(), name='profile_edit'),
    path('profile/edit_privacy/<slug:profile_slug>', UserEditPrivacySettingsView.as_view(), name='privacy_settings_edit'),
    path('delete_account/<slug:profile_slug>', DeleteAccountView.as_view(), name='delete_account'),
    path('send_restore_email/', SendRestoreAccountEmailView.as_view(), name='send_restore_email'),
    path('restore_account/<str:signed_id>/', RestoreAccountView.as_view(), name='restore_account'),
]