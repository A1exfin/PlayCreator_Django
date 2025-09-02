from rest_framework import serializers


from .validators import validate_x, validate_y


class ValidateUUIDMixin:
    uuid = serializers.UUIDField()


class ValidatePointCoordinatesMixin:
    def validate_x(self, value: float) -> float:
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y(self, value: float) -> float:
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value


class ValidateLineCoordinatesMixin:
    def validate_x1(self, value: float) -> float:
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y1(self, value: float) -> float:
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

    def validate_x2(self, value: float) -> float:
        playbook_type = self.context.get('playbook_type', None)
        validate_x(value, playbook_type)
        return value

    def validate_y2(self, value: float) -> float:
        playbook_type = self.context.get('playbook_type', None)
        validate_y(value, playbook_type)
        return value

