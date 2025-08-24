from cities_light.models import Country, City
from .services import get_ru_alternate_name


Country.__str__ = get_ru_alternate_name
City.__str__ = get_ru_alternate_name
