from django.contrib import admin
from .models import Category, Advertisement, Response, Newsletter

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'created_at', 'is_active']
    list_filter = ['category', 'created_at', 'is_active']
    search_fields = ['title', 'content', 'author__email']

@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ['advertisement', 'author', 'created_at', 'is_accepted']
    list_filter = ['is_accepted', 'created_at']
    search_fields = ['text', 'author__email', 'advertisement__title']

@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_at', 'is_sent', 'sent_at']
    list_filter = ['is_sent', 'created_at']
    readonly_fields = ['sent_at']