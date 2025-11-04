# 🎯 INSTRUCCIONES COMPLETAS - SISTEMA DE WEBHOOKS CON DOBLE NOTIFICACIÓN

## 📋 Resumen del Sistema

Este proyecto implementa un sistema completo de webhooks para chat con **doble notificación** utilizando Django + Docker. Cada mensaje genera automáticamente:
- � **Notificación de RECEPCIÓN**: Confirma que el mensaje llegó al servidor
- 💾 **Notificación de GUARDADO**: Confirma que el mensaje fue almacenado en la base de datos

## 🏗️ Arquitectura del Sistema

```
[Aplicación Externa] → [Webhook Django] → [Base de Datos]
                            ↓
                    [Sistema de Notificaciones]
                            ↓
                  [Servidor de Notificaciones Flask]
```

### Componentes Principales:

1. **Django Backend**: Procesa webhooks y maneja la lógica de negocio
2. **PostgreSQL**: Base de datos principal
3. **Redis**: Cache y sesiones
4. **Flask**: Servidor de notificaciones para recibir callbacks
5. **Sistema de Webhooks**: Notificaciones automáticas bidireccionales

## 🚀 Paso 1: Preparar el Entorno

### Instalar dependencias de Python
```powershell
pip install flask requests
```

### Verificar que Docker esté ejecutándose
```powershell
docker-compose ps
# Deberías ver backend_webhook-web-1 y backend_webhook-db-1 ejecutándose
```

## 🔔 Paso 2: Iniciar el Servidor de Notificaciones

En una terminal nueva:
```powershell
cd C:\Users\Inspiron G15\Programacion\unicuces\backend_webhook
python notification_server.py
```

**Deberías ver:**
```
🚀 Iniciando Servidor de Notificaciones...
📡 Endpoints disponibles:
   POST http://localhost:5000/notifications - Recibe notificaciones
   GET  http://localhost:5000/status - Estado del servidor
   GET  http://localhost:5000/ - Página de inicio

🔔 Esperando notificaciones...
```

## 🎮 Paso 3: Ejecutar el Ejemplo de Webhook

En otra terminal:
```powershell
python webhook_example.py
```

## 🔍 ¿Qué Verás?

### En la Terminal de `webhook_example.py`:
```
🚀 Iniciando simulación de chat con webhooks
==================================================
✅ Sala creada: Sala de Pruebas (ID: 2)

👋 Usuario se une al chat...
✅ Webhook enviado: User Juan Pérez joined the chat (2 notificaciones)

💬 Enviando mensajes...
✅ Webhook enviado: Message received and processed (2 notificaciones)
✅ Webhook enviado: Message received and processed (2 notificaciones)
...
```

### En la Terminal del `notification_server.py`:
```
============================================================
🔔 NOTIFICACIÓN #1 RECIBIDA [16:30:15]
============================================================
📥 TIPO: MENSAJE RECIBIDO
   └─ El webhook fue procesado correctamente
🆔 Event ID: 5
🏠 Sala: Sala de Pruebas (ID: 2)
💬 Mensaje:
   👤 De: Juan Pérez (juan@example.com)
   📝 Contenido: "¡Hola a todos!"
   🏷️ Tipo: text
============================================================

============================================================
🔔 NOTIFICACIÓN #2 RECIBIDA [16:30:15]
============================================================
💾 TIPO: MENSAJE GUARDADO
   └─ El mensaje fue almacenado en la base de datos
🆔 Event ID: 5
🏠 Sala: Sala de Pruebas (ID: 2)
💬 Mensaje:
   👤 De: Juan Pérez (juan@example.com)
   📝 Contenido: "¡Hola a todos!"
   🏷️ Tipo: text
============================================================
📊 RESUMEN DE NOTIFICACIONES:
   📥 Recibidas: 1
   💾 Guardadas: 1
============================================================
```

### En los Logs de Django:
```
🚀 WEBHOOK RECIBIDO: {'event_type': 'message_received', 'sender_name': 'Juan Pérez'...}
📍 Cliente IP: 172.18.0.1
🏠 Sala encontrada: Sala de Pruebas
📡 Canal de notificación: DemoApp-WebhookExample -> http://172.18.0.1:5000/notifications
📥 Enviando notificación de RECEPCIÓN...
✅ Notificación 'received' enviada a DemoApp-WebhookExample: 200
💾 Enviando notificación de GUARDADO...
✅ Notificación 'saved' enviada a DemoApp-WebhookExample: 200
```

## 🔧 Verificar el Sistema

### 1. Ver el servidor de notificaciones en el navegador:
http://localhost:5000

### 2. Verificar canales creados automáticamente:
```powershell
docker-compose exec web python manage.py shell -c "from webhook.models import WebhookSubscription; print('Suscripciones:', list(WebhookSubscription.objects.all().values('name', 'url', 'events')))"
```

### 3. Ver mensajes guardados:
http://localhost:8001/api/chat-rooms/1/messages/

### 4. Ver eventos de webhook:
http://localhost:8001/api/webhook-events/

## 🎯 Flujo Detallado del Proceso

### 1. **Aplicación Externa Se Conecta**
- `webhook_example.py` ejecuta `send_webhook()`
- Envía headers identificativos: `X-App-Name: DemoApp-WebhookExample`

### 2. **Django Recibe y Procesa**
- Detecta nueva aplicación por IP y headers
- Crea automáticamente `WebhookSubscription` apuntando a `http://IP:5000/notifications`
- Valida el payload del webhook

### 3. **Primera Notificación (Recepción)**
- Django envía `POST` a `http://IP:5000/notifications`
- Payload: `{"notification_type": "received", ...}`
- `notification_server.py` muestra "📥 MENSAJE RECIBIDO"

### 4. **Guardado en Base de Datos**
- Django crea registro `WebhookEvent`
- Django crea registro `Message`
- Actualiza relaciones en la DB

### 5. **Segunda Notificación (Guardado)**
- Django envía otro `POST` a `http://IP:5000/notifications`
- Payload: `{"notification_type": "saved", ...}`
- `notification_server.py` muestra "💾 MENSAJE GUARDADO"

## 🔍 Personalizaciones Disponibles

### Cambiar URL del Servidor de Notificaciones
En `views.py`, línea donde se crea la suscripción:
```python
'url': f"http://{client_ip}:5000/notifications",
```

### Agregar Más Tipos de Notificaciones
En `views.py`, agregar más llamadas como:
```python
self.send_custom_notification(webhook_event, "processing")
self.send_custom_notification(webhook_event, "validated")
```

### Filtrar Eventos por Aplicación
El sistema automáticamente crea canales separados por IP de la aplicación emisora.

## 🚨 Troubleshooting

### El servidor de notificaciones no recibe nada:
1. Verificar que Flask esté corriendo en puerto 5000
2. Verificar que Docker puede alcanzar `host.docker.internal:5000`
3. Revisar logs de Django: `docker-compose logs -f web`

### Error de conexión rechazada:
```powershell
# En Windows, permitir conexiones desde Docker
# O cambiar en docker-compose.yml para usar host networking
```

### No se crean suscripciones automáticamente:
1. Verificar que el webhook incluya headers identificativos
2. Revisar logs de Django para ver si se detecta la aplicación

## 🎮 Comandos Rápidos

```powershell
# Terminal 1: Servidor de notificaciones
python notification_server.py

# Terminal 2: Ver logs de Django
docker-compose logs -f web

# Terminal 3: Ejecutar ejemplo
python webhook_example.py

# Terminal 4: Verificaciones
curl http://localhost:5000/status
curl http://localhost:8001/api/webhook-events/
```

## 🎯 Próximos Pasos

1. **WebSockets**: Agregar notificaciones en tiempo real en el navegador
2. **Múltiples Canales**: Diferentes URLs para diferentes tipos de eventos
3. **Autenticación**: Tokens para verificar suscriptores legítimos
4. **Rate Limiting**: Limitar notificaciones por minuto
5. **Retry Logic**: Reintentar notificaciones fallidas

¡Disfruta viendo el sistema completo en acción! 🚀