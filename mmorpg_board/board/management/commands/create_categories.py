from django.core.management.base import BaseCommand
from board.models import Category


class Command(BaseCommand):
    help = 'Создает начальные категории объявлений'

    def handle(self, *args, **kwargs):
        categories = [
            'Танки',
            'Хилы',
            'ДД',
            'Торговцы',
            'Гильдмастеры',
            'Квестгиверы',
            'Кузнецы',
            'Кожевники',
            'Зельевары',
            'Мастера заклинаний'
        ]

        for category_name in categories:
            Category.objects.get_or_create(name=category_name)
            self.stdout.write(f'Категория: {category_name}')

        self.stdout.write(self.style.SUCCESS('Категории созданы!'))