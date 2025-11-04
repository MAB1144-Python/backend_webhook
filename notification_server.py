#!/usr/bin/env python3
"""
Servidor de notificaciones que recibe las notificaciones del sistema de webhooks.
Este servidor simula una aplicación externa que está suscrita a eventos del chat.
"""

from flask import Flask, request, jsonify
from datetime import datetime
import json

app = Flask(__name__)

# Contador de notificaciones recibidas
notification_count = {"received": 0, "saved": 0}

@app.route('/notifications', methods=['POST'])
def receive_notification():
    """Endpoint que recibe las notificaciones del sistema de chat"""
    
    try:
        data = request.get_json()
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        notification_type = data.get('notification_type', 'unknown')
        notification_count[notification_type] = notification_count.get(notification_type, 0) + 1
        
        print(f"\n{'='*60}")
        print(f"🔔 NOTIFICACIÓN #{notification_count.get(notification_type, 0)} RECIBIDA [{timestamp}]")
        print(f"{'='*60}")
        
        if notification_type == "received":
            print(f"📥 TIPO: MENSAJE RECIBIDO")
            print(f"   └─ El webhook fue procesado correctamente")
            
        elif notification_type == "saved":
            print(f"💾 TIPO: MENSAJE GUARDADO")  
            print(f"   └─ El mensaje fue almacenado en la base de datos")
            
        # Información del evento
        print(f"🆔 Event ID: {data.get('event_id')}")
        print(f"📅 Timestamp: {data.get('timestamp')}")
        print(f"🎯 Event Type: {data.get('event_type')}")
        
        # Información de la sala
        if 'chat_room' in data:
            room = data['chat_room']
            print(f"🏠 Sala: {room.get('name')} (ID: {room.get('id')})")
        
        # Información del mensaje (si existe)
        if 'message' in data and data['message']:
            msg = data['message']
            print(f"💬 Mensaje:")
            print(f"   👤 De: {msg.get('sender_name')} ({msg.get('sender_email')})")
            print(f"   📝 Contenido: \"{msg.get('content')}\"")
            print(f"   🏷️ Tipo: {msg.get('message_type')}")
            print(f"   🕐 Enviado: {msg.get('timestamp')}")
        
        # Información de la fuente
        if 'source_info' in data:
            source = data['source_info']
            print(f"📡 Fuente: IP {source.get('ip')}")
        
        print(f"{'='*60}")
        print(f"📊 RESUMEN DE NOTIFICACIONES:")
        print(f"   📥 Recibidas: {notification_count.get('received', 0)}")
        print(f"   💾 Guardadas: {notification_count.get('saved', 0)}")
        print(f"{'='*60}\n")
        
        # Responder al sistema
        return jsonify({
            "status": "notification_received",
            "notification_type": notification_type,
            "processed_at": datetime.now().isoformat(),
            "message": f"Notificación '{notification_type}' procesada correctamente"
        })
        
    except Exception as e:
        print(f"❌ Error procesando notificación: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/status', methods=['GET'])
def get_status():
    """Endpoint para verificar el estado del servidor de notificaciones"""
    return jsonify({
        "status": "active",
        "notifications_received": notification_count,
        "uptime": datetime.now().isoformat(),
        "endpoints": {
            "notifications": "/notifications",
            "status": "/status"
        }
    })

@app.route('/', methods=['GET'])
def home():
    """Página de inicio con información del servidor"""
    return f"""
    <h1>🔔 Servidor de Notificaciones</h1>
    <h2>Estado: ✅ ACTIVO</h2>
    
    <h3>📊 Estadísticas</h3>
    <ul>
        <li>📥 Notificaciones de recepción: {notification_count.get('received', 0)}</li>
        <li>💾 Notificaciones de guardado: {notification_count.get('saved', 0)}</li>
        <li>📊 Total: {sum(notification_count.values())}</li>
    </ul>
    
    <h3>📡 Endpoints Disponibles</h3>
    <ul>
        <li><code>POST /notifications</code> - Recibe notificaciones del sistema</li>
        <li><code>GET /status</code> - Estado del servidor (JSON)</li>
        <li><code>GET /</code> - Esta página</li>
    </ul>
    
    <h3>🚀 Instrucciones</h3>
    <ol>
        <li>Ejecuta este servidor: <code>python notification_server.py</code></li>
        <li>Ejecuta el sistema Django: <code>docker-compose up</code></li>
        <li>Ejecuta el ejemplo: <code>python webhook_example.py</code></li>
        <li>Ve las notificaciones en tiempo real en la consola</li>
    </ol>
    
    <p><small>Actualiza esta página para ver estadísticas actualizadas</small></p>
    """

if __name__ == '__main__':
    print("🚀 Iniciando Servidor de Notificaciones...")
    print("📡 Endpoints disponibles:")
    print("   POST http://localhost:5000/notifications - Recibe notificaciones")
    print("   GET  http://localhost:5000/status - Estado del servidor")
    print("   GET  http://localhost:5000/ - Página de inicio")
    print("\n🔔 Esperando notificaciones...\n")
    
    app.run(
        host='0.0.0.0',  # Permite conexiones desde Docker
        port=5000, 
        debug=True
    )