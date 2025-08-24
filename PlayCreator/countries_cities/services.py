def get_ru_alternate_name(obj):
    for name in obj.alternate_names.split(';'):
        # if len(name) > 0 and ('А' <= name[0] <= 'Я' or 'а' <= name[0] <= 'я'):
        #     return name
        if any(('А' <= char <= 'Я' or 'а' <= char <= 'я' for char in name)):
            return name
    return obj.name
