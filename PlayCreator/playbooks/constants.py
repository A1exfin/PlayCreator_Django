from typing import TYPE_CHECKING, Final

from collections import namedtuple

field_size = namedtuple('FieldSize', 'length width')
max_first_team_position = namedtuple('FirstTeamPosition', 'football flag')
thickness = namedtuple('Thickness', 'min max')
zoom = namedtuple('Zoom', 'min max')
font_size = namedtuple('FontSize', 'min max')

FOOTBALL_FIELD_SIZE = field_size(1200, 534)
FLAG_FIELD_SIZE = field_size(1400, 508)

PLAYER_SIZE = 20

PLAYBOOK_NAME_MAX_LENGTH = 50
SCHEME_NAME_MAX_LENGTH = 50

MAX_FIRST_TEAM_POSITION = max_first_team_position(100, 50)
ZOOM = zoom(0, 200)

LINE_THICKNESS = thickness(2, 6)

FONT_SIZE = font_size(8, 36)
