def get_eng_translite_str(s: str) -> str:
    abc = {'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo', 'ж': 'j', 'з': 'z', 'и': 'i',
           'й': 'i', 'к': 'k', 'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
           'ф': 'f', 'х': 'h', 'ц': 'c', 'ч': 'ch', 'ш': 'sh', 'щ': 'shya', 'ъ': '', 'ы': 'i', 'ь': '', 'э': 'ie',
           'ю': 'yu', 'я': 'ya'}
    return ''.join(abc[letter] if abc.get(letter, False) else letter for letter in s.lower())


def validate_id_type_from_ajax(*args: str) -> bool:
    '''Функция проверяет что в AJAX-запросе пришло целое число'''
    for pk in args:
        try:
            int(pk)
        except ValueError:
            return False
    return True


def validate_id_in_database(model, pk: str) -> bool:
    '''Функция проверяет есть ли запись в базе данных для переданной модели (model)'''
    return model.objects.filter(pk=pk).exists()


def is_ajax(request):
    return any([
            request.META.get("HTTP_X_REQUESTED_WITH") == "XMLHttpRequest",
            request.content_type == "application/json",
            request.META.get("HTTP_ACCEPT") == "application/json",
        ])
