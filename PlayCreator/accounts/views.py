from time import sleep

from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.core.mail import send_mail
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from django.db.models import Q, F, Prefetch
from django.db import transaction
from django.http import JsonResponse, Http404, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import DetailView, ListView, UpdateView
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext as _
from django.utils.timezone import now
from django.contrib.auth.mixins import LoginRequiredMixin

from allauth.account.models import EmailAddress
from allauth.account.views import LoginView, SignupView, PasswordResetView, PasswordResetFromKeyView, EmailView,\
    PasswordChangeView, ConfirmEmailView
from allauth.account.forms import AddEmailForm
from allauth.account.utils import send_email_confirmation
from allauth.socialaccount.providers.oauth2.views import OAuth2LoginView

from Config import settings
from teams.models import Team, UserTeamMembership
from interaction_with_team.models import Invitation, RequestToJoin
from .services import send_restore_account_email
from .forms import ProfileEditionForm, CustomChangePasswordForm, ProfilePrivacySettingsForm, EmailManagementForm, RestoreAccountForm
from .models import Profile, ProfilePrivacySettings
from notifications.services import send_player_delete_account_and_kicked_notification, delete_all_notifications_for_user


class CustomSignupView(SignupView):
    def get(self, request, *args, **kwargs):
        return HttpResponseRedirect(reverse('app') + '?modal=signup')

    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(2)
        form = self.get_form()
        if not form.is_valid():
            return JsonResponse({'success': False, 'errors': form.errors})
        super().post(request, *args, **kwargs)
        return JsonResponse({'success': True})


class CustomLoginView(LoginView):
    def get(self, request, *args, **kwargs):
        return HttpResponseRedirect(reverse('app') + '?modal=signin')

    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(2)
        form = self.get_form()
        if not form.is_valid():
            return JsonResponse({'success': False, 'errors': form.errors})
        login = form.cleaned_data['login']
        user_model = get_user_model()
        if form._is_login_email(login):
            user = user_model.objects.get(emailaddress__email=login)
        else:
            user = user_model.objects.get(username=login)
        if not user.emailaddress_set.filter(verified=True).exists():
            if user.emailaddress_set.filter(confirmation__link_expiry__gt=now()).exists():
                return JsonResponse({
                    'success': False,
                    'errors': {'__all__': [_('Вход запрещён. У вас нет подтверждённых адресов электронной почты.'
                                             ' Перейдте по ссылке, в отправленном вам письме, для подтверждения.'
                                             ' Если вы не получили письмо, проверьте папку "Спам".')]
                               }
                })
            send_email_confirmation(request, user, email=user.email)
            return JsonResponse({
                'success': False,
                'errors': {'__all__': [_('Вход запрещён. У вас нет подтверждённых адресов электронной почты.'
                                         ' На ваш адресс электронной почты, указанный при регистрации,'
                                         ' отправлено письмо со ссылкой для подтверждения.'
                                         ' Если вы не получили письмо, проверьте папку "Спам".')]
                           }
            })
        if not user.is_active:
            return JsonResponse({'success': False, 'redirect_url': reverse('app') + '?modal=restore-account'})
        super().post(request, *args, **kwargs)
        return JsonResponse({'success': True})


class CustomConfirmEmailView(ConfirmEmailView):
    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        if response.status_code == 200 and not response.context_data['confirmation']:
            messages.add_message(request, messages.ERROR, _('Ссылка некорректна или срок её действия истек.'
                                                            ' Если срок действия ссылки истёк, попробуйте войти'
                                                            ' с правильными логином и паролем, и на вашу почту,'
                                                            ' указанную при регистрации, будет отправлено'
                                                            ' письмо для подтверждения почты.'),
                                 extra_tags="warning-modal")
            return HttpResponseRedirect(reverse('app') + '?modal=warning')
        elif response.status_code == 302:
            messages.add_message(request, messages.ERROR, _('Ваша электронная почта успешно подтверждена, можете войти.'), extra_tags="warning-modal")
            return HttpResponseRedirect(reverse('app') + '?modal=warning')
        return response


class SendPasswordResetEmailView(PasswordResetView):
    def get(self, request, *args, **kwargs):
        return HttpResponseRedirect(reverse('app') + '?modal=password-reset')

    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(2)
        form = self.get_form()
        if not form.is_valid():
            return JsonResponse({'success': False, 'errors': form.errors})
        email = form.cleaned_data['email']
        deleted_user_id = get_user_model().objects.filter(emailaddress__email=email, emailaddress__verified=True, is_active=False).values_list('pk', flat=True).first()
        if deleted_user_id:
            send_restore_account_email(request, user_id=deleted_user_id, email=email,
                                       message=_('Вы получили это письмо, потому что вы или кто-то другой запросили'
                                                 ' сброс пароля для вашей учетной записи.'
                                                 ' \nЕсли это были не вы, просто проигнорируйте это письмо.'
                                                 ' Нажмите на ссылку ниже, чтобы восстановить вашу учётную запись,'
                                                 ' т.к. она была удалена.'))
        elif EmailAddress.objects.filter(email=email, verified=True).exists():
            super().post(request, *args, **kwargs)
        return JsonResponse(
            {'success': True,
             'message': [_('We have sent you an email. If you have not received it please check your spam folder. Otherwise contact us if you do not receive it in a few minutes.')]
             }
        )


class ResetPasswordView(PasswordResetFromKeyView):
    template_name = 'accounts/set_new_password.html'
    extra_context = {'title': _('Установка нового пароля')}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['password1'].widget.attrs.update({
            'class': 'form-control rounded-3',
            'placeholder': ''
        })
        form.fields['password2'].widget.attrs.update({
            'class': 'form-control rounded-3',
            'placeholder': ''
        })
        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['title'] = _('Вход выполнен')
        elif context.get('token_fail', None):
            context['title'] = _('Неправильный ключ')
        return context

    def post(self, request, *args, **kwargs):
        form_class = self.get_form_class()
        form = self.get_form(form_class)
        if not form.is_valid():
            return JsonResponse({'success': False, 'errors': form.errors})
        self.form_valid(form)
        messages.add_message(request, messages.SUCCESS, _('Ваш пароль успешно изменен. Можете войти с новым паролем.'), extra_tags='warning-modal')
        return JsonResponse({'success': True, 'redirect_url': reverse('app') + '?modal=warning'})


class SendRestoreAccountEmailView(View):
    form_class = RestoreAccountForm

    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(2)
        form = self.form_class(request.POST)
        if not form.is_valid():
            return JsonResponse({'success': False, 'errors': form.errors})
        email = form.cleaned_data['email']
        user_id = get_user_model().objects.filter(emailaddress__email=email, emailaddress__verified=True, is_active=False).values_list('pk', flat=True).first()
        if user_id:
            send_restore_account_email(request, user_id, email,
                                       message=_(f'Вы получили это письмо, потому что вы или кто-то другой запросили'
                                                 f' восстановление вашей учетной записи.'
                                                 f'\nЕсли это были не вы, просто проигнорируйте это письмо. Нажмите на ссылку ниже, чтобы восстановить вашу учётную запись.'))
        return JsonResponse({'success': True, 'message': _('На ваш адрес электронной почты отправлено письмо со ссылкой для восстановления аккаунта.')})


class RestoreAccountView(View):
    def get(self, request, signed_id, *args, **kwargs):
        signer = TimestampSigner()
        try:
            user_id = signer.unsign(signed_id, max_age=7 * 24 * 60 * 60)
        except SignatureExpired:
            messages.add_message(request, messages.ERROR, _('Ошибка! Срок действия ссылки истёк.'), extra_tags="warning-modal")
            return HttpResponseRedirect(reverse('app') + '?modal=warning')
        except BadSignature:
            messages.add_message(request, messages.ERROR, _('Ошибка! Неверная ссылка.'), extra_tags="warning-modal")
            return HttpResponseRedirect(reverse('app') + '?modal=warning')
        user = get_object_or_404(get_user_model(), id=user_id, is_active=False)
        user.is_active = True
        user.save()
        messages.add_message(request, messages.SUCCESS, _('Ваш аккаунт успешно восстановлен!'), extra_tags="warning-modal")
        return HttpResponseRedirect(reverse('app') + '?modal=warning')


class SocialLoginAjaxView(OAuth2LoginView):

    def get(self, request, *args, **kwargs):
        print('get SocialLoginAjaxView')
        return super(SocialLoginAjaxView, self).get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        response = super(SocialLoginAjaxView, self).post(request, *args, **kwargs)
        print('post SocialLoginAjaxView')
        # return response


class UsersListView(ListView):
    model = Profile
    template_name = 'accounts/users_list.html'
    context_object_name = 'profiles'
    extra_context = {'title': _('Список игроков')}

    def get_queryset(self, *args, **kwargs):
        queryset = self.model.objects_active.all().select_related('user').only('slug', 'user__id', 'user__username')
        return queryset


class UserProfileView(DetailView):
    model = Profile
    slug_url_kwarg = 'profile_slug'
    context_object_name = 'profile'
    extra_context = {'title': _('Профиль: ')}
    template_name = 'accounts/user_profile.html'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if not obj.user.is_active:
            self.template_name = 'accounts/deleted_profile.html'
        return obj

    def get_queryset(self):
        queryset = self.model.objects.all()
        return queryset

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(**kwargs)
        viewed_profile = self.object
        if viewed_profile.sex:
            viewed_profile.sex_display = viewed_profile.Sex(viewed_profile.sex).label

        # Получение списка команд, и статуса игрока в командах, для отображения их в профиле игрока
        profile_user_id = viewed_profile.user.pk
        teams_with_player_info = Team.objects.filter(team_memb__user=profile_user_id).\
            only('id', 'name', 'slug').\
            annotate(user_status=F('team_memb__status'),
                     user_positions=F('team_memb__positions'),
                     user_number=F('team_memb__number'))
        for team in teams_with_player_info:
            # team.user_status_display = dict(UserTeamMembership.Status).get(team.user_status, team.user_status)
            team.user_status_display = UserTeamMembership.Status(team.user_status).label
        context['teams_with_player_info'] = teams_with_player_info

        # Получение списка команд, в которые авторизованный пользователь может пригласить игрока, в профиль которого он зашёл
        current_user = self.request.user
        if not isinstance(current_user, AnonymousUser):
            current_user_teams = Team.objects.filter(team_memb__user=current_user,
                                                     team_memb__status__in=[UserTeamMembership.Status.HEAD, UserTeamMembership.Status.COACH]).\
                only('name', 'slug').\
                prefetch_related(Prefetch('team_invitations',
                                          queryset=Invitation.objects.filter(is_accepted=None, invitee=profile_user_id),
                                          to_attr='sent_invitation')).\
                prefetch_related(Prefetch('team_requests',
                                          queryset=RequestToJoin.objects.filter(is_accepted=None, requester=profile_user_id),
                                          to_attr='sent_request'))

            context['current_user_teams'] = current_user_teams
        # Получение полей профиля, которые может посмотреть текущий пользователь, зашедший в этот профиль
        displayed_fields = viewed_profile.displayed_fields.copy()
        if profile_user_id != current_user.pk:
            fields_current_user_can_see = viewed_profile.privacy_settings.get_fields_can_visitor_see(current_user)
            fields_current_user_cant_see = list(viewed_profile.privacy_fields - fields_current_user_can_see)
            for field in fields_current_user_cant_see:
                displayed_fields[f'{field}'] = False
        context['displayed_fields'] = displayed_fields
        return context


class UserProfileEditView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = ProfileEditionForm
    email_management_form = EmailManagementForm
    add_email_form = AddEmailForm
    change_password_form = CustomChangePasswordForm
    privacy_settings_form = ProfilePrivacySettingsForm
    template_name = 'accounts/user_profile_edit.html'
    slug_url_kwarg = 'profile_slug'
    extra_context = {'title': _('Редактирование профиля: ')}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['email_management_form'] = self.email_management_form(self.object.user)
        context['can_add_email'] = EmailAddress.objects.can_add_email(self.request.user)
        context['add_email_form'] = self.add_email_form
        context['change_password_form'] = self.change_password_form
        context['privacy_settings_form'] = self.privacy_settings_form(instance=self.object.privacy_settings)
        return context

    def get_object(self, queryset=None):
        return get_object_or_404(Profile, user=self.request.user)

    def form_valid(self, form):
        # if settings.DEBUG:
        #     sleep(2)
        profile = form.save(commit=True)
        return JsonResponse({'success': True, 'redirect_url': profile.get_absolute_url()})

    def form_invalid(self, form):
        # if settings.DEBUG:
        #     sleep(2)
        return JsonResponse({'success': False, 'errors': form.errors})


class CustomPasswordEditView(LoginRequiredMixin, PasswordChangeView):
    def get(self, request, *args, **kwargs):
        raise Http404

    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(1)
        form_class = self.get_form_class()
        form = self.get_form(form_class)
        if form.is_valid():
            self.form_valid(form)
            return JsonResponse({'success': True, 'message': [_('Ваш пароль успешно изменён.')]})
        else:
            self.form_invalid(form)
            return JsonResponse({'success': False, 'errors': form.errors})


class CustomEmailManagementView(LoginRequiredMixin, EmailView):
    def get(self, request, *args, **kwargs):
        raise Http404

    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(1)
        if "action_add" in request.POST:
            form_class = self.get_form_class()
            form = self.get_form(form_class)
            if form.is_valid():
                self.form_valid(form)
                user_emails_count = EmailAddress.objects.filter(user=request.user).count()
                email_id = f'email_radio_{user_emails_count}'
                email = form.cleaned_data['email']
                name = 'email'
                email_verified = EmailAddress.objects.filter(user=request.user, email=email).values_list('verified', flat=True).first()
                messages_list = [message.message for message in messages.get_messages(request)]
                messages_list.insert(0, _('Новый адрес электронной почты успешно добавлен.'))
                response = {'success': True, 'message': messages_list, 'email_id': email_id, 'email': email,
                            'name': name, 'verified': _('Подтверждён') if email_verified else _('Не подтверждён')}
            else:
                self.form_invalid(form)
                response = {'success': False, 'errors': form.errors}
            return JsonResponse(response)
        elif email_address := request.POST.get("email", None):
            email_address_obj = get_object_or_404(EmailAddress, user=request.user, email=email_address)
            if "action_send" in request.POST:
                if email_address_obj.verified:
                    return JsonResponse({'success': False, 'message': [_('Данный адрес электронной почты уже подтверждён.')]})
                if EmailAddress.objects.filter(email=email_address, confirmation__link_expiry__gt=now()).exists():
                # if email_address_obj.confirmation and email_address_obj.confirmation.link_expiry > now():
                    # Дата истечения ссылки добавляется в момент отправки письма в сигналах.
                    return JsonResponse({'success': False, 'message': [_('Подтверждающее письмо уже отправлено. Проверьте почту.')]})
                super().post(request, *args, **kwargs)
                messages_list = [message.message for message in messages.get_messages(request)]
                return JsonResponse({'success': True, 'message': messages_list})
            elif "action_remove" in request.POST:
                if request.user.emailaddress_set.all().count() <= 1:
                    return JsonResponse({'success': False, 'message': [_('У вас должен быть хотя бы один адрес электронной почты.')]})
                if email_address_obj.primary:
                    return JsonResponse({'success': False, 'message': [_('Нельзя удалить основной адрес электронной почты.')]})
                super().post(request, *args, **kwargs)
                messages_list = [message.message for message in messages.get_messages(request)]
                return JsonResponse({'success': True, 'message': messages_list})
            elif "action_primary" in request.POST:
                if email_address_obj.primary:
                    return JsonResponse({'success': False, 'message': [_('Данный адрес электронной почты уже является основным.')]})
                if not email_address_obj.verified:
                    return JsonResponse({'success': False, 'message': [_('Основным можно выбрать только подтврждённый адрес электронной почты.')]})
                super().post(request, *args, **kwargs)
                messages_list = [message.message for message in messages.get_messages(request)]
                return JsonResponse({'success': True, 'message': messages_list})
            else:
                return JsonResponse({'success': False, 'message': [_('Неверные данные.')]})
        else:
            return JsonResponse({'success': False, 'message': [_('Неверные данные.')]})


class UserEditPrivacySettingsView(LoginRequiredMixin, View):
    model = ProfilePrivacySettings
    form_class = ProfilePrivacySettingsForm

    def get(self, request, *args, **kwargs):
        raise Http404

    def post(self, request, *args, **kwargs):
        # if settings.DEBUG:
        #     sleep(1)
        profile = get_object_or_404(Profile, slug=kwargs['profile_slug'])
        form = self.form_class(request.POST, instance=profile.privacy_settings)
        if not form.is_valid():
            return JsonResponse({'success': False, 'errors': form.errors})
        form.save()
        return JsonResponse({'success': True, 'message': _('Настройки сохранены.')})


class DeleteAccountView(LoginRequiredMixin, View):
    @transaction.atomic()
    def post(self, request, *args, **kwargs):
        # ########################################################Жёсткое удаление привязанных соц аккаунтов
        # if settings.DEBUG:
        #     sleep(1)
        #     return JsonResponse({'success': True, 'message': _('Ваш профиль успешно удалён.')})
            # return JsonResponse({'success': False, 'message': _('Ошибка')})
        current_user = request.user
        deleted_profile_slug = kwargs.get('profile_slug')
        deleted_profile = get_object_or_404(Profile, user=current_user, slug=deleted_profile_slug)
        teams_deleted_profile_head = current_user.user_memb.filter(status=UserTeamMembership.Status.HEAD).values_list('team__name', flat=True)
        if teams_deleted_profile_head:
            # teams_deleted_profile_head = ['warriors', 'Бизоны', 'Спартак']
            teams_str = ', '.join(map(lambda team: f'"{team}"', list(teams_deleted_profile_head)))
            response = {'success': False}
            if len(teams_deleted_profile_head) > 1:
                response['message'] = _('Вы являетсь главой команд: {teams}. Для удаления вашего аккаунта передайте управление этими командами другим членам команд, либо расформируйте эти команды.'.format(teams=teams_str))
            else:
                response['message'] = _('Вы являетсь главой команды: {teams}. Для удаления вашего аккаунта передайте управление этой командой другому члену команды, либо расформируйте эту команду.'.format(teams=teams_str))
            return JsonResponse(response)
        deleted_profile.user.user_memb.all().delete()
        delete_all_notifications_for_user(current_user)
        # Получение списка команд (в которых состоит удаляющий аккаунт пользователь) с их правлением
        # и отправка правлению каждой команды уведомления об удалении аккаунта пользователя
        # и исключении этого пользователя из команды
        teams_with_management = Team.objects.filter(team_memb__user__profile=deleted_profile)\
            .prefetch_related(Prefetch('team_memb',
                                       queryset=UserTeamMembership.objects.filter(status__in=[UserTeamMembership.Status.HEAD,
                                                                                              UserTeamMembership.Status.COACH]).select_related('user'),
                                       to_attr='management_memberships'))
        for team in teams_with_management:
            team.management = [membership.user for membership in team.management_memberships]
        send_player_delete_account_and_kicked_notification(teams_with_management, deleted_profile.user)

        deleted_profile.soft_delete()
        # if settings.DEBUG:
        #     print(1/0)
        response = {'success': True,
                    'message': _('Ваш профиль успешно удалён.')}
        return JsonResponse(response)

