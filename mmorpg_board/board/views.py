from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q

from .models import Advertisement, Response, Category
from .forms import AdvertisementForm, ResponseForm


def home(request):
    ads = Advertisement.objects.filter(is_active=True).select_related('author', 'category')

    category_id = request.GET.get('category')
    if category_id:
        ads = ads.filter(category_id=category_id)

    search_query = request.GET.get('search')
    if search_query:
        ads = ads.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query)
        )

    paginator = Paginator(ads, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': category_id,
        'search_query': search_query or '',
    }
    return render(request, 'board/home.html', context)


@login_required
def create_advertisement(request):
    if request.method == 'POST':
        form = AdvertisementForm(request.POST)
        if form.is_valid():
            advertisement = form.save(commit=False)
            advertisement.author = request.user
            advertisement.save()
            messages.success(request, 'Объявление успешно создано!')
            return redirect('advertisement_detail', pk=advertisement.pk)
    else:
        form = AdvertisementForm()

    return render(request, 'board/create_advertisement.html', {'form': form})


@login_required
def edit_advertisement(request, pk):
    advertisement = get_object_or_404(Advertisement, pk=pk, author=request.user)

    if request.method == 'POST':
        form = AdvertisementForm(request.POST, instance=advertisement)
        if form.is_valid():
            form.save()
            messages.success(request, 'Объявление успешно обновлено!')
            return redirect('advertisement_detail', pk=advertisement.pk)
    else:
        form = AdvertisementForm(instance=advertisement)

    context = {
        'form': form,
        'advertisement': advertisement,
    }
    return render(request, 'board/edit_advertisement.html', context)


def advertisement_detail(request, pk):
    advertisement = get_object_or_404(Advertisement, pk=pk)
    responses = advertisement.responses.all().select_related('author')

    response_form = None
    if request.user.is_authenticated and request.user != advertisement.author:
        user_has_response = Response.objects.filter(
            advertisement=advertisement,
            author=request.user
        ).exists()

        if not user_has_response:
            response_form = ResponseForm()

    context = {
        'advertisement': advertisement,
        'responses': responses,
        'response_form': response_form,
    }
    return render(request, 'board/advertisement_detail.html', context)


@login_required
def create_response(request, pk):
    advertisement = get_object_or_404(Advertisement, pk=pk)

    if request.user == advertisement.author:
        messages.error(request, 'Вы не можете оставить отклик на собственное объявление!')
        return redirect('advertisement_detail', pk=pk)

    if Response.objects.filter(advertisement=advertisement, author=request.user).exists():
        messages.error(request, 'Вы уже оставляли отклик на это объявление!')
        return redirect('advertisement_detail', pk=pk)

    if request.method == 'POST':
        form = ResponseForm(request.POST)
        if form.is_valid():
            response = form.save(commit=False)
            response.advertisement = advertisement
            response.author = request.user
            response.save()

            send_mail(
                subject=f'Новый отклик на ваше объявление "{advertisement.title}"',
                message=f'''Здравствуйте, {advertisement.author.email}!

Пользователь {request.user.email} оставил отклик на ваше объявление "{advertisement.title}".

Текст отклика:
{response.text}

Просмотреть все отклики вы можете в личном кабинете:
http://{request.get_host()}/my-responses/

С уважением,
Команда MMORPG Доски''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[advertisement.author.email],
                fail_silently=True,
            )

            messages.success(request, 'Ваш отклик успешно отправлен!')
            return redirect('advertisement_detail', pk=pk)

    return redirect('advertisement_detail', pk=pk)


@login_required
def my_responses(request):
    user_advertisements = Advertisement.objects.filter(author=request.user)
    responses = Response.objects.filter(advertisement__in=user_advertisements).select_related('advertisement', 'author')

    advertisement_id = request.GET.get('advertisement')
    if advertisement_id:
        responses = responses.filter(advertisement_id=advertisement_id)

    status = request.GET.get('status')
    if status == 'accepted':
        responses = responses.filter(is_accepted=True)
    elif status == 'pending':
        responses = responses.filter(is_accepted=False)

    paginator = Paginator(responses, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'user_advertisements': user_advertisements,
        'selected_advertisement': advertisement_id,
        'selected_status': status,
    }
    return render(request, 'board/my_responses.html', context)


@login_required
def accept_response(request, pk):
    response = get_object_or_404(Response, pk=pk, advertisement__author=request.user)

    if not response.is_accepted:
        response.is_accepted = True
        response.save()

        send_mail(
            subject='Ваш отклик принят!',
            message=f'''Здравствуйте, {response.author.email}!

Ваш отклик на объявление "{response.advertisement.title}" был принят автором.

Текст вашего отклика:
{response.text}

Поздравляем! Теперь вы можете связаться с автором объявления.

С уважением,
Команда MMORPG Доски''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[response.author.email],
            fail_silently=True,
        )

        messages.success(request, 'Отклик принят! Уведомление отправлено автору.')

    return redirect('my_responses')


@login_required
def delete_response(request, pk):
    response = get_object_or_404(Response, pk=pk, advertisement__author=request.user)
    response.delete()
    messages.success(request, 'Отклик удален!')
    return redirect('my_responses')