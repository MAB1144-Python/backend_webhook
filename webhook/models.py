from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json

# Create your models here.

class ChatRoom(models.Model):
    """Modelo para representar una sala de chat"""
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Sala de Chat"
        verbose_name_plural = "Salas de Chat"


class Message(models.Model):
    """Modelo para representar un mensaje del chat"""
    MESSAGE_TYPES = [
        ('text', 'Texto'),
        ('image', 'Imagen'),
        ('file', 'Archivo'),
        ('webhook', 'Webhook'),
    ]
    
    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender_name = models.CharField(max_length=255)
    sender_email = models.EmailField(blank=True, null=True)
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES, default='text')
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)  # Para datos adicionales del webhook
    timestamp = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.sender_name}: {self.content[:50]}..."
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Mensaje"
        verbose_name_plural = "Mensajes"


class WebhookEvent(models.Model):
    """Modelo para registrar eventos de webhook recibidos"""
    EVENT_TYPES = [
        ('message_received', 'Mensaje Recibido'),
        ('user_joined', 'Usuario Se Unió'),
        ('user_left', 'Usuario Se Fue'),
        ('typing_start', 'Empezó a Escribir'),
        ('typing_stop', 'Dejó de Escribir'),
        ('custom', 'Evento Personalizado'),
    ]
    
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    source_ip = models.GenericIPAddressField()
    headers = models.JSONField(default=dict)
    payload = models.JSONField(default=dict)
    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, null=True, blank=True)
    message = models.ForeignKey(Message, on_delete=models.CASCADE, null=True, blank=True)
    processed = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.event_type} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Evento Webhook"
        verbose_name_plural = "Eventos Webhook"


class WebhookSubscription(models.Model):
    """Modelo para manejar suscripciones a webhooks"""
    name = models.CharField(max_length=255)
    url = models.URLField()
    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='subscriptions')
    events = models.JSONField(default=list)  # Lista de eventos a los que está suscrito
    secret_key = models.CharField(max_length=255, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.name} - {self.url}"
    
    class Meta:
        verbose_name = "Suscripción Webhook"
        verbose_name_plural = "Suscripciones Webhook"
