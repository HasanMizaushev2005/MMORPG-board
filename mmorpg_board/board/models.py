from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Название")

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name


class Advertisement(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='advertisements', verbose_name="Автор")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='advertisements',
                                 verbose_name="Категория")
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    content = models.TextField(verbose_name="Содержание")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    is_active = models.BooleanField(default=True, verbose_name="Активно")

    class Meta:
        verbose_name = 'Объявление'
        verbose_name_plural = 'Объявления'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('advertisement_detail', kwargs={'pk': self.pk})


class Response(models.Model):
    advertisement = models.ForeignKey(Advertisement, on_delete=models.CASCADE, related_name='responses',
                                      verbose_name="Объявление")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='responses', verbose_name="Автор")
    text = models.TextField(verbose_name="Текст отклика")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_accepted = models.BooleanField(default=False, verbose_name="Принят")

    class Meta:
        verbose_name = 'Отклик'
        verbose_name_plural = 'Отклики'
        ordering = ['-created_at']
        unique_together = ['advertisement', 'author']

    def __str__(self):
        return f"Отклик от {self.author.email} на '{self.advertisement.title}'"


class Newsletter(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    content = models.TextField(verbose_name="Содержание")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_sent = models.BooleanField(default=False, verbose_name="Отправлено")
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата отправки")

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'
        ordering = ['-created_at']

    def __str__(self):
        return self.title