from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
import json
import hashlib
import hmac
from datetime import datetime

from .models import ChatRoom, Message, WebhookEvent, WebhookSubscription
from .serializers import (
    ChatRoomSerializer, MessageSerializer, MessageCreateSerializer,
    WebhookEventSerializer, WebhookPayloadSerializer
)

# Create your views here.

class ChatRoomViewSet(viewsets.ModelViewSet):
    """ViewSet para manejar las salas de chat"""
    queryset = ChatRoom.objects.all()
    serializer_class = ChatRoomSerializer
    permission_classes = [AllowAny]  # Cambiar según necesidades de seguridad


class MessageViewSet(viewsets.ModelViewSet):
    """ViewSet para manejar los mensajes"""
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [AllowAny]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer
    
    def get_queryset(self):
        queryset = Message.objects.all()
        chat_room_id = self.request.query_params.get('chat_room', None)
        if chat_room_id is not None:
            queryset = queryset.filter(chat_room_id=chat_room_id)
        return queryset


@method_decorator(csrf_exempt, name='dispatch')
class WebhookReceiver(APIView):
    """Vista para recibir webhooks de chat"""
    permission_classes = [AllowAny]
    
    def create_or_get_subscription(self, client_ip, chat_room, app_name=None):
        """Crea automáticamente una suscripción para nuevas aplicaciones"""
        
        # Detectar nombre de la aplicación desde headers o usar IP
        if not app_name:
            app_name = f"App-{client_ip.replace('.', '-')}"
        
        # Buscar suscripción existente
        subscription, created = WebhookSubscription.objects.get_or_create(
            name=app_name,
            chat_room=chat_room,
            defaults={
                'url': f"http://{client_ip}:5000/notifications",  # URL por defecto
                'events': ["message_received", "user_joined", "user_left"],
                'is_active': True
            }
        )
        
        if created:
            print(f"🆕 Canal de notificación creado para {app_name}")
        else:
            print(f"📡 Usando canal existente para {app_name}")
            
        return subscription

    def post(self, request):
        try:
            # Log de debug
            print(f"\n🚀 WEBHOOK RECIBIDO: {request.data}")
            
            # Obtener IP del cliente
            client_ip = self.get_client_ip(request)
            print(f"📍 Cliente IP: {client_ip}")
            
            # Obtener headers
            headers = {
                key: value for key, value in request.META.items() 
                if key.startswith('HTTP_') or key in ['CONTENT_TYPE', 'CONTENT_LENGTH']
            }
            
            # Detectar nombre de la aplicación desde headers
            app_name = headers.get('HTTP_X_APP_NAME', f"App-{client_ip}")
            
            # Validar payload
            serializer = WebhookPayloadSerializer(data=request.data)
            if not serializer.is_valid():
                print(f"❌ Errores de validación: {serializer.errors}")
                return Response({
                    'error': 'Invalid payload', 
                    'details': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
            
            data = serializer.validated_data
            print(f"✅ Datos validados: {data}")
            
            # Verificar que la sala de chat existe
            try:
                chat_room = ChatRoom.objects.get(id=data['chat_room_id'])
                print(f"🏠 Sala encontrada: {chat_room.name}")
            except ChatRoom.DoesNotExist:
                print(f"❌ Sala con ID {data['chat_room_id']} no encontrada")
                available_rooms = list(ChatRoom.objects.all().values('id', 'name'))
                print(f"📋 Salas disponibles: {available_rooms}")
                return Response({
                    'error': 'Chat room not found',
                    'chat_room_id': data['chat_room_id'],
                    'available_rooms': available_rooms
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Crear o obtener suscripción automáticamente
            subscription = self.create_or_get_subscription(client_ip, chat_room, app_name)
            print(f"📡 Canal de notificación: {subscription.name} -> {subscription.url}")
            
            # Crear evento webhook
            webhook_event = WebhookEvent.objects.create(
                event_type=data['event_type'],
                source_ip=client_ip,
                headers=headers,
                payload=request.data,
                chat_room=chat_room
            )
            
            # Procesar según el tipo de evento
            response_data = self.process_webhook_event(webhook_event, data)
            
            return Response(response_data, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': 'Internal server error',
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def process_webhook_event(self, webhook_event, data):
        """Procesa el evento webhook según su tipo"""
        
        if data['event_type'] == 'message_received':
            # 1. PRIMERA NOTIFICACIÓN: Mensaje recibido
            print("📥 Enviando notificación de RECEPCIÓN...")
            self.send_received_notification(webhook_event)
            
            # 2. Crear nuevo mensaje en la base de datos
            message = Message.objects.create(
                chat_room=webhook_event.chat_room,
                sender_name=data['sender_name'],
                sender_email=data.get('sender_email', ''),
                message_type=data.get('message_type', 'text'),
                content=data.get('message_content', ''),
                metadata=data.get('metadata', {})
            )
            
            # Asociar mensaje al evento
            webhook_event.message = message
            webhook_event.processed = True
            webhook_event.save()
            
            # 3. SEGUNDA NOTIFICACIÓN: Mensaje guardado
            print("💾 Enviando notificación de GUARDADO...")
            self.send_saved_notification(webhook_event)
            
            return {
                'status': 'success',
                'message': 'Message received and processed',
                'message_id': message.id,
                'event_id': webhook_event.id,
                'notifications_sent': 2
            }
        
        elif data['event_type'] == 'user_joined':
            # Procesar evento de usuario que se unió
            webhook_event.processed = True
            webhook_event.save()
            
            self.notify_subscribers(webhook_event)
            
            return {
                'status': 'success',
                'message': f"User {data['sender_name']} joined the chat",
                'event_id': webhook_event.id
            }
        
        elif data['event_type'] == 'user_left':
            # Procesar evento de usuario que se fue
            webhook_event.processed = True
            webhook_event.save()
            
            self.notify_subscribers(webhook_event)
            
            return {
                'status': 'success',
                'message': f"User {data['sender_name']} left the chat",
                'event_id': webhook_event.id
            }
        
        else:
            # Evento personalizado o no reconocido
            webhook_event.processed = True
            webhook_event.save()
            
            return {
                'status': 'success',
                'message': 'Event processed',
                'event_type': data['event_type'],
                'event_id': webhook_event.id
            }
    
    def notify_subscribers(self, webhook_event, notification_type="received"):
        """Notifica a los suscriptores sobre el evento"""
        # Obtener suscripciones activas para esta sala
        subscriptions = WebhookSubscription.objects.filter(
            chat_room=webhook_event.chat_room,
            is_active=True
        )
        
        # Filtrar por eventos en Python (compatible con SQLite)
        filtered_subscriptions = []
        for subscription in subscriptions:
            if webhook_event.event_type in subscription.events:
                filtered_subscriptions.append(subscription)
        
        for subscription in filtered_subscriptions:
            try:
                # Preparar payload de notificación
                payload = {
                    "notification_type": notification_type,  # "received" o "saved"
                    "timestamp": datetime.now().isoformat(),
                    "event_id": webhook_event.id,
                    "event_type": webhook_event.event_type,
                    "chat_room": {
                        "id": webhook_event.chat_room.id,
                        "name": webhook_event.chat_room.name
                    },
                    "source_info": {
                        "ip": webhook_event.source_ip,
                        "headers": webhook_event.headers
                    }
                }
                
                # Agregar datos del mensaje si existe
                if webhook_event.message:
                    payload["message"] = {
                        "id": webhook_event.message.id,
                        "sender_name": webhook_event.message.sender_name,
                        "sender_email": webhook_event.message.sender_email,
                        "content": webhook_event.message.content,
                        "message_type": webhook_event.message.message_type,
                        "timestamp": webhook_event.message.timestamp.isoformat()
                    }
                
                # Enviar notificación HTTP
                import requests
                response = requests.post(
                    subscription.url,
                    json=payload,
                    timeout=10,
                    headers={
                        'Content-Type': 'application/json',
                        'X-Webhook-Source': 'chat-system',
                        'X-Notification-Type': notification_type
                    }
                )
                
                print(f"✅ Notificación '{notification_type}' enviada a {subscription.name}: {response.status_code}")
                
            except Exception as e:
                print(f"❌ Error enviando notificación '{notification_type}' a {subscription.name}: {e}")
    
    def send_received_notification(self, webhook_event):
        """Envía notificación de que el mensaje fue recibido"""
        self.notify_subscribers(webhook_event, "received")
    
    def send_saved_notification(self, webhook_event):
        """Envía notificación de que el mensaje fue guardado"""
        self.notify_subscribers(webhook_event, "saved")
    
    def get_client_ip(self, request):
        """Obtiene la IP del cliente"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


@api_view(['GET'])
@permission_classes([AllowAny])
def chat_room_messages(request, room_id):
    """Endpoint para obtener mensajes de una sala específica"""
    try:
        chat_room = ChatRoom.objects.get(id=room_id)
        messages = Message.objects.filter(chat_room=chat_room).order_by('-timestamp')[:50]
        serializer = MessageSerializer(messages, many=True)
        
        return Response({
            'chat_room': ChatRoomSerializer(chat_room).data,
            'messages': serializer.data
        })
    
    except ChatRoom.DoesNotExist:
        return Response({
            'error': 'Chat room not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([AllowAny])
def send_message(request):
    """Endpoint para enviar un mensaje directamente (no via webhook)"""
    serializer = MessageCreateSerializer(data=request.data)
    if serializer.is_valid():
        message = serializer.save()
        
        # Crear evento webhook para el mensaje enviado
        WebhookEvent.objects.create(
            event_type='message_received',
            source_ip=request.META.get('REMOTE_ADDR', ''),
            headers={'direct_api': True},
            payload=request.data,
            chat_room=message.chat_room,
            message=message,
            processed=True
        )
        
        return Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def webhook_events(request):
    """Endpoint para obtener eventos de webhook"""
    events = WebhookEvent.objects.all()[:100]  # Últimos 100 eventos
    serializer = WebhookEventSerializer(events, many=True)
    return Response(serializer.data)


# Vista de ejemplo para testing
def webhook_test_page(request):
    """Página simple para testear webhooks"""
    chat_rooms = ChatRoom.objects.all()
    context = {
        'chat_rooms': chat_rooms
    }
    return render(request, 'webhook/test.html', context)
