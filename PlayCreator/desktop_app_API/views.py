from rest_framework.viewsets import GenericViewSet
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.mixins import CreateModelMixin, RetrieveModelMixin, UpdateModelMixin, DestroyModelMixin, ListModelMixin
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from rest_framework import status

from .serialazers import PlaybookDetailSerializer, PlaybookListSerializer, CurrentUserTeamsWithPlaybooksSerializer
from playbooks.models import Playbook
from .validators import validate_playbook_type
from teams.models import Team


class PlaybooksViewSet(CreateModelMixin, RetrieveModelMixin, UpdateModelMixin, DestroyModelMixin, GenericViewSet):
    queryset = Playbook.objects.all() \
        .prefetch_related('schemes') \
        .prefetch_related('schemes__rectangles') \
        .prefetch_related('schemes__ellipses') \
        .prefetch_related('schemes__labels') \
        .prefetch_related('schemes__pencil_lines') \
        .prefetch_related('schemes__players') \
        .prefetch_related('schemes__players__lines') \
        .prefetch_related('schemes__players__final_action_arrows') \
        .prefetch_related('schemes__players__final_action_lines')
    serializer_class = PlaybookDetailSerializer
    permission_classes = (AllowAny, )

    @transaction.atomic()
    def create(self, request, *args, **kwargs):
        playbook_type = request.data.get('type', None)
        playbook_type = validate_playbook_type(playbook_type)
        serializer = self.get_serializer(data=request.data)
        serializer.context['playbook_type'] = playbook_type
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        print(1 / 0)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class CurrentUserTeamsWithPlaybooksView(ListModelMixin, GenericViewSet):
    serializer_class = CurrentUserTeamsWithPlaybooksSerializer

    def get_queryset(self):
        current_user = self.request.user
        return current_user.team_set.all().prefetch_related('playbooks')

