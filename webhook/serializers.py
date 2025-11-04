from rest_framework import serializers
from .models import ChatRoom, Message, WebhookEvent, WebhookSubscription


class ChatRoomSerializer(serializers.ModelSerializer):
    messages_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatRoom
        fields = ['id', 'name', 'description', 'created_at', 'is_active', 'messages_count']
    
    def get_messages_count(self, obj):
        return obj.messages.count()


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'chat_room', 'sender_name', 'sender_email', 'message_type', 
                 'content', 'metadata', 'timestamp', 'is_read']
        read_only_fields = ['id', 'timestamp']


class MessageCreateSerializer(serializers.ModelSerializer):
    chat_room_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Message
        fields = ['chat_room_id', 'sender_name', 'sender_email', 'message_type', 
                 'content', 'metadata']
    
    def create(self, validated_data):
        chat_room_id = validated_data.pop('chat_room_id')
        chat_room = ChatRoom.objects.get(id=chat_room_id)
        validated_data['chat_room'] = chat_room
        return super().create(validated_data)


class WebhookEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebhookEvent
        fields = ['id', 'event_type', 'source_ip', 'headers', 'payload', 
                 'chat_room', 'message', 'processed', 'created_at']
        read_only_fields = ['id', 'created_at']


class WebhookSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebhookSubscription
        fields = ['id', 'name', 'url', 'chat_room', 'events', 'secret_key', 
                 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class WebhookPayloadSerializer(serializers.Serializer):
    """Serializer para validar payloads de webhook entrantes"""
    EVENT_TYPES = [
        ('message_received', 'Mensaje Recibido'),
        ('user_joined', 'Usuario Se Unió'),
        ('user_left', 'Usuario Se Fue'),
        ('typing_start', 'Empezó a Escribir'),
        ('typing_stop', 'Dejó de Escribir'),
        ('custom', 'Evento Personalizado'),
    ]
    
    MESSAGE_TYPES = [
        ('text', 'Texto'),
        ('image', 'Imagen'),
        ('file', 'Archivo'),
        ('webhook', 'Webhook'),
    ]
    
    event_type = serializers.ChoiceField(choices=EVENT_TYPES)
    chat_room_id = serializers.IntegerField()
    sender_name = serializers.CharField(max_length=255)
    sender_email = serializers.EmailField(required=False, allow_blank=True)
    message_content = serializers.CharField(required=False, allow_blank=True)
    message_type = serializers.ChoiceField(choices=MESSAGE_TYPES, default='text')
    metadata = serializers.DictField(required=False, default=dict)
    timestamp = serializers.DateTimeField(required=False)