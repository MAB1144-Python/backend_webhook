#!/usr/bin/env python3
"""
Demostración del proceso de creación de canales de comunicación
"""

import requests
import json
from datetime import datetime

def demonstrate_channel_creation():
    print("🔄 DEMOSTRACIÓN: ¿CUÁNDO SE CREAN LOS CANALES DE COMUNICACIÓN?")
    print("=" * 70)
    
    # URLs del sistema
    BASE_URL = "http://localhost:8001"
    WEBHOOK_URL = f"{BASE_URL}/webhook/receive/"
    API_URL = f"{BASE_URL}/api"
    
    print("\n📍 PASO 1: Estado inicial - NO hay canales de comunicación")
    print("-" * 50)
    
    # Verificar suscripciones existentes ANTES del primer webhook
    try:
        response = requests.get(f"{API_URL}/webhook-subscriptions/")
        if response.status_code == 200:
            subscriptions = response.json()
            print(f"📊 Suscripciones existentes: {len(subscriptions)}")
            if subscriptions:
                for sub in subscriptions:
                    print(f"   🔗 {sub['name']} -> {sub['url']}")
            else:
                print("   🚫 NO HAY CANALES DE COMUNICACIÓN AÚN")
    except Exception as e:
        print(f"   ⚠️ No se pudo verificar: {e}")
    
    # Crear una sala para la demo
    print(f"\n📍 PASO 2: Crear sala de chat (si no existe)")
    print("-" * 50)
    
    room_data = {"name": "Canal Demo", "description": "Para demostrar creación de canales"}
    try:
        response = requests.post(f"{API_URL}/chat-rooms/", json=room_data)
        if response.status_code == 201:
            room = response.json()
            room_id = room['id']
            print(f"✅ Sala creada: {room['name']} (ID: {room_id})")
        else:
            # Si ya existe, obtener la primera disponible
            response = requests.get(f"{API_URL}/chat-rooms/")
            rooms = response.json()
            if rooms:
                room_id = rooms[0]['id']
                print(f"✅ Usando sala existente: {rooms[0]['name']} (ID: {room_id})")
            else:
                print("❌ No se pudo obtener sala")
                return
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    print(f"\n📍 PASO 3: 🚀 PRIMERA APLICACIÓN SE CONECTA")
    print("-" * 50)
    print("🔥 MOMENTO CLAVE: Este es cuando se crea el canal automáticamente!")
    
    # Simular primera aplicación (AppA)
    headers_app_a = {
        'Content-Type': 'application/json',
        'X-App-Name': 'ChatApp-Mobile',
        'X-App-Version': '1.0.0',
        'User-Agent': 'MobileApp/1.0'
    }
    
    webhook_data_a = {
        "event_type": "message_received",
        "chat_room_id": room_id,
        "sender_name": "María González",
        "sender_email": "maria@empresa.com",
        "message_content": "¡Primera conexión desde app móvil!",
        "message_type": "text",
        "timestamp": datetime.now().isoformat()
    }
    
    print(f"📱 AppA (ChatApp-Mobile) enviando su primer webhook...")
    try:
        response = requests.post(WEBHOOK_URL, json=webhook_data_a, headers=headers_app_a)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Respuesta: {result}")
            print(f"   🎯 Notificaciones enviadas: {result.get('notifications_sent', 0)}")
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
    
    # Verificar que se creó el canal
    print(f"\n📍 RESULTADO: Verificar creación del canal")
    print("-" * 50)
    
    try:
        response = requests.get(f"{API_URL}/webhook-subscriptions/")
        if response.status_code == 200:
            subscriptions = response.json()
            print(f"📊 Suscripciones después del primer webhook: {len(subscriptions)}")
            for sub in subscriptions:
                print(f"   🆕 NUEVO CANAL: {sub['name']}")
                print(f"      📡 URL: {sub['url']}")
                print(f"      🎯 Eventos: {sub['events']}")
                print(f"      ✅ Activo: {sub['is_active']}")
                print(f"      📅 Creado: {sub['created_at']}")
    except Exception as e:
        print(f"❌ Error verificando canales: {e}")
    
    print(f"\n📍 PASO 4: 🚀 SEGUNDA APLICACIÓN SE CONECTA")
    print("-" * 50)
    
    # Simular segunda aplicación (AppB)
    headers_app_b = {
        'Content-Type': 'application/json',
        'X-App-Name': 'ChatApp-Desktop',
        'X-App-Version': '2.1.0',
        'User-Agent': 'DesktopApp/2.1'
    }
    
    webhook_data_b = {
        "event_type": "message_received",
        "chat_room_id": room_id,
        "sender_name": "Carlos Rodríguez",
        "sender_email": "carlos@empresa.com",
        "message_content": "¡Primera conexión desde app de escritorio!",
        "message_type": "text",
        "timestamp": datetime.now().isoformat()
    }
    
    print(f"🖥️ AppB (ChatApp-Desktop) enviando su primer webhook...")
    try:
        response = requests.post(WEBHOOK_URL, json=webhook_data_b, headers=headers_app_b)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Respuesta: {result}")
            print(f"   🎯 Notificaciones enviadas: {result.get('notifications_sent', 0)}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Verificar que se creó el segundo canal
    print(f"\n📍 RESULTADO FINAL: Estado de todos los canales")
    print("-" * 50)
    
    try:
        response = requests.get(f"{API_URL}/webhook-subscriptions/")
        if response.status_code == 200:
            subscriptions = response.json()
            print(f"📊 Total de canales de comunicación: {len(subscriptions)}")
            
            for i, sub in enumerate(subscriptions, 1):
                print(f"\n   🔗 CANAL #{i}: {sub['name']}")
                print(f"      📡 URL notificaciones: {sub['url']}")
                print(f"      🎯 Eventos suscritos: {', '.join(sub['events'])}")
                print(f"      🏠 Sala de chat: {sub['chat_room_name']}")
                print(f"      ✅ Estado: {'Activo' if sub['is_active'] else 'Inactivo'}")
                
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print(f"\n" + "=" * 70)
    print("🎯 RESUMEN: ¿CUÁNDO SE CREAN LOS CANALES?")
    print("=" * 70)
    print("✅ 1. AUTOMÁTICAMENTE cuando una nueva aplicación envía su primer webhook")
    print("✅ 2. SE DETECTA por la combinación de:")
    print("     - 🏷️ Nombre de aplicación (header X-App-Name)")
    print("     - 📍 IP del cliente")
    print("     - 🏠 Sala de chat específica")
    print("✅ 3. SE CONFIGURA automáticamente con:")
    print("     - 📡 URL de notificación (basada en IP del cliente)")
    print("     - 🎯 Eventos por defecto (message_received, user_joined, user_left)")
    print("     - ✅ Estado activo")
    print("✅ 4. CADA APLICACIÓN tiene su propio canal independiente")
    print("✅ 5. NO REQUIERE configuración manual previa")
    
    print(f"\n🔥 EL SISTEMA CREA CANALES 'ON-THE-FLY' (AL VUELO)")
    print("   → La primera vez que una app se conecta = Canal creado")
    print("   → Conexiones posteriores = Usa canal existente")

if __name__ == "__main__":
    try:
        demonstrate_channel_creation()
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrumpida")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()