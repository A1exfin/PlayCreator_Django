from django.db import models
from django.urls import reverse
from .services import get_directory_path


class NewsPost(models.Model):
    title = models.CharField(max_length=150, verbose_name='Заголовок')
    photo = models.ImageField(upload_to=get_directory_path, verbose_name='Фото', blank=True)
    content = models.TextField(verbose_name='Контент')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата публикации')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')
    is_published = models.BooleanField(default=True, verbose_name='Опубликованно')

    def save(self, *args, **kwargs):
        if not self.pk:
            saved_photo = self.photo
            self.photo = None
            super().save(*args, **kwargs)
            self.photo = saved_photo
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('news_post', kwargs={'pk': self.pk})

    def __str__(self):
        return f'{self.title}, pk: {self.pk}'

    # def __repr__(self):
    #     return f'<{self.__class__.__name__}: (pk: {self.pk}; title: {self.title}, is_published: {self.is_published}) at {hex(id(self))}>'

    class Meta:
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'
        ordering = ['-created_at']
        db_table = 'news_posts'