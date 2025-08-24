def get_directory_path(instance, file_name):
    return f'teams/team_{instance.playbook.team.pk}/playbooks/playbook_{instance.playbook.pk}/{file_name}'
