from django.contrib import admin
from .models import ChatRoom, Message, WebhookEvent, WebhookSubscription

# Register your models here.

@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender_name', 'chat_room', 'message_type', 'content_preview', 'timestamp', 'is_read']
    list_filter = ['message_type', 'is_read', 'timestamp', 'chat_room']
    search_fields = ['sender_name', 'sender_email', 'content']
    readonly_fields = ['timestamp']
    raw_id_fields = ['chat_room']
    
    def content_preview(self, obj):
        return obj.content[:50] + "..." if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Contenido'


@admin.register(WebhookEvent)
class WebhookEventAdmin(admin.ModelAdmin):
    list_display = ['event_type', 'chat_room', 'source_ip', 'processed', 'created_at']
    list_filter = ['event_type', 'processed', 'created_at']
    search_fields = ['source_ip', 'event_type']
    readonly_fields = ['created_at', 'headers', 'payload']
    raw_id_fields = ['chat_room', 'message']


@admin.register(WebhookSubscription)
class WebhookSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['name', 'url', 'chat_room', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'url']
    readonly_fields = ['created_at']
    raw_id_fields = ['chat_room']
