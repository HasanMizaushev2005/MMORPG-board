from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User

@receiver(post_save, sender=User)
def send_welcome_email(sender, instance, created, **kwargs):
    if created and instance.email:
        send_mail(
            subject='Добро пожаловать на MMORPG Доску объявлений!',
            message=f'''Приветствуем вас, {instance.email}!

Вы успешно зарегистрировались на нашей доске объявлений для MMORPG.

Для завершения регистрации необходимо подтвердить ваш email адрес.

После подтверждения email вы сможете:
1. Создавать свои объявления
2. Откликаться на объявления других игроков
3. Управлять откликами на ваши объявления

Удачной игры!

С уважением,
Команда MMORPG Доски''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[instance.email],
            fail_silently=True,
        )