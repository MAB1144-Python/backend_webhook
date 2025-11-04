from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Configurar el router para los ViewSets
router = DefaultRouter()
router.register(r'chat-rooms', views.ChatRoomViewSet)
router.register(r'messages', views.MessageViewSet)

app_name = 'webhook'

urlpatterns = [
    # API endpoints con DRF router
    path('api/', include(router.urls)),
    
    # Webhook endpoints
    path('webhook/receive/', views.WebhookReceiver.as_view(), name='webhook-receive'),
    
    # Endpoints adicionales
    path('api/chat-rooms/<int:room_id>/messages/', views.chat_room_messages, name='room-messages'),
    path('api/send-message/', views.send_message, name='send-message'),
    path('api/webhook-events/', views.webhook_events, name='webhook-events'),
    
    # Página de prueba
    path('test/', views.webhook_test_page, name='test-page'),
]