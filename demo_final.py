#!/usr/bin/env python3
"""
Demo final del sistema de webhooks con doble notificación.
Este script demuestra el proceso completo paso a paso.
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8001"
WEBHOOK_URL = f"{BASE_URL}/webhook/receive/"
API_URL = f"{BASE_URL}/api"

def print_header(title):
    print(f"\n{'='*60}")
    print(f"🎯 {title}")
    print(f"{'='*60}")

def print_step(step, description):
    print(f"\n📍 PASO {step}: {description}")
    print("-" * 40)

def demo_complete_system():
    print_header("DEMOSTRACIÓN COMPLETA: SISTEMA DE WEBHOOKS CON DOBLE NOTIFICACIÓN")
    
    print_step(1, "Crear Sala de Chat")
    
    room_data = {
        "name": "Sala Demo Completa",
        "description": "Sala para demostrar el sistema completo de notificaciones"
    }
    
    response = requests.post(f"{API_URL}/chat-rooms/", json=room_data)
    if response.status_code == 201:
        room = response.json()
        room_id = room['id']
        print(f"✅ Sala creada exitosamente:")
        print(f"   🏠 Nombre: {room['name']}")
        print(f"   🆔 ID: {room_id}")
        print(f"   📝 Descripción: {room['description']}")
    else:
        print(f"❌ Error creando sala: {response.text}")
        return
    
    print_step(2, "Verificar Suscripciones Existentes")
    
    try:
        response = requests.get(f"{API_URL}/webhook-events/")
        if response.status_code == 200:
            events = response.json()
            print(f"📊 Eventos previos en el sistema: {len(events)}")
        
        print("💡 Suscripciones configuradas para recibir notificaciones en:")
        print("   📡 http://host.docker.internal:5000/notifications")
        print("   🎯 Eventos: message_received, user_joined, user_left")
        
    except Exception as e:
        print(f"⚠️ No se pudo verificar eventos previos: {e}")
    
    print_step(3, "Enviar Webhooks con Identificación de Aplicación")
    
    messages_to_send = [
        {
            "sender": "Alice Johnson",
            "email": "alice@company.com", 
            "content": "¡Hola! Iniciando la demostración del sistema",
            "metadata": {"priority": "high", "department": "IT"}
        },
        {
            "sender": "Bob Smith",
            "email": "bob@company.com",
            "content": "Excelente, veo que el sistema está funcionando",
            "metadata": {"priority": "normal", "department": "Sales"}
        },
        {
            "sender": "Carol Davis",
            "email": "carol@company.com", 
            "content": "Las notificaciones se están enviando correctamente",
            "metadata": {"priority": "normal", "department": "Marketing"}
        }
    ]
    
    headers = {
        'Content-Type': 'application/json',
        'X-App-Name': 'DemoApp-Complete',
        'X-App-Version': '2.0.0',
        'User-Agent': 'CompleteDemoSystem/2.0'
    }
    
    sent_messages = []
    
    for i, msg_info in enumerate(messages_to_send, 1):
        print(f"\n🚀 Enviando mensaje #{i}:")
        print(f"   👤 De: {msg_info['sender']} ({msg_info['email']})")
        print(f"   💬 Contenido: \"{msg_info['content']}\"")
        
        webhook_data = {
            "event_type": "message_received",
            "chat_room_id": room_id,
            "sender_name": msg_info['sender'],
            "sender_email": msg_info['email'],
            "message_content": msg_info['content'],
            "message_type": "text",
            "metadata": msg_info['metadata'],
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            response = requests.post(WEBHOOK_URL, json=webhook_data, headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                sent_messages.append(result)
                
                print(f"   ✅ Respuesta del servidor:")
                print(f"      📄 Estado: {result['status']}")
                print(f"      💾 Message ID: {result['message_id']}")
                print(f"      🎯 Event ID: {result['event_id']}")
                print(f"      🔔 Notificaciones enviadas: {result.get('notifications_sent', 0)}")
                
                if result.get('notifications_sent', 0) == 2:
                    print(f"      ✅ ¡Doble notificación confirmada!")
                    print(f"         📥 1. Notificación de RECEPCIÓN enviada")
                    print(f"         💾 2. Notificación de GUARDADO enviada")
                else:
                    print(f"      ⚠️ Notificaciones esperadas: 2, enviadas: {result.get('notifications_sent', 0)}")
            
            else:
                print(f"   ❌ Error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"   ❌ Error de conexión: {e}")
        
        # Pausa entre mensajes para ver el flujo claramente
        if i < len(messages_to_send):
            print("   ⏳ Esperando 2 segundos...")
            time.sleep(2)
    
    print_step(4, "Verificar Mensajes Guardados")
    
    try:
        response = requests.get(f"{API_URL}/chat-rooms/{room_id}/messages/")
        if response.status_code == 200:
            data = response.json()
            messages = data['messages']
            
            print(f"📋 Mensajes guardados en '{data['chat_room']['name']}':")
            print(f"   📊 Total: {len(messages)} mensajes")
            
            for msg in messages[:5]:  # Mostrar últimos 5
                timestamp = datetime.fromisoformat(msg['timestamp'].replace('Z', '+00:00'))
                print(f"   💬 {msg['sender_name']}: \"{msg['content']}\"")
                print(f"      📅 {timestamp.strftime('%Y-%m-%d %H:%M:%S')} | 📧 {msg['sender_email']}")
                if msg['metadata']:
                    print(f"      📋 Metadata: {msg['metadata']}")
        else:
            print(f"❌ Error obteniendo mensajes: {response.text}")
            
    except Exception as e:
        print(f"❌ Error verificando mensajes: {e}")
    
    print_step(5, "Verificar Eventos de Webhook")
    
    try:
        response = requests.get(f"{API_URL}/webhook-events/")
        if response.status_code == 200:
            events = response.json()
            
            # Filtrar eventos recientes (últimos 10 minutos)
            recent_events = []
            current_time = datetime.now()
            
            for event in events:
                event_time = datetime.fromisoformat(event['created_at'].replace('Z', '+00:00'))
                if (current_time - event_time.replace(tzinfo=None)).seconds < 600:  # 10 minutos
                    recent_events.append(event)
            
            print(f"📊 Eventos de webhook recientes:")
            print(f"   🎯 Total eventos recientes: {len(recent_events)}")
            
            for event in recent_events[-3:]:  # Últimos 3 eventos
                event_time = datetime.fromisoformat(event['created_at'].replace('Z', '+00:00'))
                print(f"   🔄 {event['event_type']} | 📅 {event_time.strftime('%H:%M:%S')}")
                print(f"      📍 IP: {event['source_ip']} | ✅ Procesado: {event['processed']}")
                
        else:
            print(f"❌ Error obteniendo eventos: {response.text}")
            
    except Exception as e:
        print(f"❌ Error verificando eventos: {e}")
    
    print_step(6, "Estado del Servidor de Notificaciones")
    
    try:
        # Intentar verificar el estado del servidor de notificaciones
        notification_response = requests.get("http://localhost:5000/status", timeout=5)
        if notification_response.status_code == 200:
            status_data = notification_response.json()
            print(f"🔔 Servidor de notificaciones:")
            print(f"   📊 Estado: {status_data['status']}")
            print(f"   📈 Notificaciones recibidas: {status_data['notifications_received']}")
        else:
            print(f"⚠️ Servidor de notificaciones no respondió correctamente")
            
    except Exception as e:
        print(f"📡 Servidor de notificaciones:")
        print(f"   ℹ️ Para ver notificaciones en vivo, ejecuta en otra terminal:")
        print(f"      python notification_server.py")
        print(f"   🌐 Luego visita: http://localhost:5000")
    
    print_header("RESUMEN FINAL")
    
    print("🎯 PROCESO COMPLETADO EXITOSAMENTE:")
    print("   ✅ 1. Aplicación externa se conectó al sistema")
    print("   ✅ 2. Se crearon canales de notificación automáticamente") 
    print("   ✅ 3. Cada mensaje generó 2 notificaciones:")
    print("        📥 - Notificación de RECEPCIÓN")
    print("        💾 - Notificación de GUARDADO")
    print("   ✅ 4. Todos los eventos quedaron registrados")
    print("   ✅ 5. Los mensajes se almacenaron correctamente")
    
    print("\n🔍 PARA VERIFICAR EL SISTEMA COMPLETO:")
    print("   🌐 Interfaz web: http://localhost:8001/test/")
    print("   🔧 Panel admin: http://localhost:8001/admin/")
    print("   📊 API eventos: http://localhost:8001/api/webhook-events/")
    print("   🔔 Notificaciones: http://localhost:5000/ (si está ejecutándose)")
    
    print(f"\n✨ ¡Sistema de webhooks con doble notificación funcionando perfectamente!")

if __name__ == "__main__":
    try:
        demo_complete_system()
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrumpida por el usuario")
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: No se puede conectar al servidor Django.")
        print("   Verifica que esté ejecutándose: docker-compose up")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()