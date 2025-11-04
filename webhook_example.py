#!/usr/bin/env python3
"""
Script de ejemplo para enviar webhooks al sistema de chat
Uso: python webhook_example.py
"""

import requests
import json
import time
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:8001"
WEBHOOK_URL = f"{BASE_URL}/webhook/receive/"
API_URL = f"{BASE_URL}/api"

def create_chat_room(name, description=""):
    """Crea una sala de chat"""
    url = f"{API_URL}/chat-rooms/"
    data = {
        "name": name,
        "description": description,
        "is_active": True
    }
    
    response = requests.post(url, json=data)
    if response.status_code == 201:
        room = response.json()
        print(f"✅ Sala creada: {room['name']} (ID: {room['id']})")
        return room
    else:
        print(f"❌ Error creando sala: {response.text}")
        return None

def send_webhook(event_type, chat_room_id, sender_name, message_content="", **kwargs):
    """Envía un webhook al sistema"""
    data = {
        "event_type": event_type,
        "chat_room_id": chat_room_id,
        "sender_name": sender_name,
        "sender_email": kwargs.get("sender_email", "test@example.com"),
        "message_content": message_content,
        "message_type": kwargs.get("message_type", "text"),
        "metadata": kwargs.get("metadata", {}),
        "timestamp": datetime.now().isoformat()
    }
    
    # Headers para identificar la aplicación
    headers = {
        'Content-Type': 'application/json',
        'X-App-Name': 'DemoApp-WebhookExample',
        'X-App-Version': '1.0.0',
        'User-Agent': 'WebhookExample/1.0'
    }
    
    response = requests.post(WEBHOOK_URL, json=data, headers=headers)
    if response.status_code == 200:
        result = response.json()
        notifications_sent = result.get('notifications_sent', 0)
        print(f"✅ Webhook enviado: {result.get('message', 'OK')} ({notifications_sent} notificaciones)")
        return result
    else:
        print(f"❌ Error enviando webhook: {response.text}")
        return None

def get_chat_messages(room_id):
    """Obtiene los mensajes de una sala"""
    url = f"{API_URL}/chat-rooms/{room_id}/messages/"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📋 Mensajes en {data['chat_room']['name']}:")
        for msg in data['messages'][:10]:  # Últimos 10 mensajes
            timestamp = datetime.fromisoformat(msg['timestamp'].replace('Z', '+00:00'))
            print(f"  👤 {msg['sender_name']}: {msg['content']}")
            print(f"     📅 {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        return data
    else:
        print(f"❌ Error obteniendo mensajes: {response.text}")
        return None

def demo_chat_simulation():
    """Simulación completa de un chat con webhooks"""
    print("🚀 Iniciando simulación de chat con webhooks")
    print("=" * 50)
    
    # 1. Crear sala de chat
    room = create_chat_room("Sala de Pruebas", "Sala para demostrar webhooks")
    if not room:
        return
    
    room_id = room['id']
    
    # 2. Simular usuario que se une
    print("\n👋 Usuario se une al chat...")
    send_webhook(
        "user_joined", 
        room_id, 
        "Juan Pérez",
        metadata={"user_id": 123, "join_time": datetime.now().isoformat()}
    )
    
    time.sleep(1)
    
    # 3. Enviar algunos mensajes
    messages = [
        "¡Hola a todos!",
        "Este es un ejemplo de webhook para chat",
        "¿Cómo están?",
        "Estoy probando el sistema de mensajes",
    ]
    
    print("\n💬 Enviando mensajes...")
    for i, msg in enumerate(messages):
        sender = f"Usuario{i+1}"
        send_webhook(
            "message_received",
            room_id,
            sender,
            msg,
            sender_email=f"usuario{i+1}@example.com",
            metadata={"message_id": i+1, "priority": "normal"}
        )
        time.sleep(0.5)
    
    # 4. Simular evento de typing
    print("\n⌨️ Usuario escribiendo...")
    send_webhook(
        "typing_start",
        room_id,
        "María García",
        metadata={"typing_indicator": True}
    )
    
    time.sleep(2)
    
    send_webhook(
        "typing_stop",
        room_id,
        "María García",
        metadata={"typing_indicator": False}
    )
    
    # 5. Mensaje de María
    send_webhook(
        "message_received",
        room_id,
        "María García",
        "¡Genial! El sistema funciona perfecto 🎉",
        sender_email="maria@example.com",
        message_type="text",
        metadata={"contains_emoji": True}
    )
    
    # 6. Simular envío de imagen
    print("\n📸 Enviando imagen...")
    send_webhook(
        "message_received",
        room_id,
        "Carlos López",
        "imagen_selfie.jpg",
        message_type="image",
        metadata={
            "file_url": "https://example.com/images/selfie.jpg",
            "file_size": 245760,
            "dimensions": "1920x1080"
        }
    )
    
    # 7. Usuario se va
    print("\n👋 Usuario se va del chat...")
    send_webhook(
        "user_left",
        room_id,
        "Juan Pérez",
        metadata={"user_id": 123, "leave_time": datetime.now().isoformat()}
    )
    
    # 8. Mostrar mensajes finales
    print("\n📋 Mensajes finales en la sala:")
    get_chat_messages(room_id)
    
    print("\n✅ Simulación completada!")
    print(f"🌐 Visita http://localhost:8001/test/ para ver la interfaz web")
    print(f"🔧 Admin panel: http://localhost:8001/admin/")

def demo_api_endpoints():
    """Demuestra los diferentes endpoints disponibles"""
    print("\n🔍 Probando endpoints de la API:")
    print("=" * 40)
    
    # Listar salas
    print("📋 Obteniendo salas de chat...")
    response = requests.get(f"{API_URL}/chat-rooms/")
    if response.status_code == 200:
        rooms = response.json()
        print(f"   Encontradas {len(rooms)} salas")
        for room in rooms:
            print(f"   - {room['name']} (ID: {room['id']})")
    
    # Listar eventos de webhook
    print("\n📊 Obteniendo eventos de webhook...")
    response = requests.get(f"{API_URL}/webhook-events/")
    if response.status_code == 200:
        events = response.json()
        print(f"   Encontrados {len(events)} eventos")
        for event in events[:5]:  # Primeros 5
            timestamp = datetime.fromisoformat(event['created_at'].replace('Z', '+00:00'))
            print(f"   - {event['event_type']} desde {event['source_ip']} - {timestamp.strftime('%H:%M:%S')}")

if __name__ == "__main__":
    try:
        demo_chat_simulation()
        demo_api_endpoints()
    except requests.exceptions.ConnectionError:
        print("❌ Error: No se puede conectar al servidor.")
        print("   Asegúrate de que el servidor Django esté ejecutándose en http://localhost:8001")
        print("   Ejecuta: docker-compose up")
    except KeyboardInterrupt:
        print("\n👋 Simulación interrumpida por el usuario")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")