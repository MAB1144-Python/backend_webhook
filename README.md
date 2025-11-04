# 🚀 Webhook Chat Backend

Sistema de chat backend con Django y Docker que permite recibir y procesar webhooks para el envío de mensajes en tiempo real.

## 🏗️ Arquitectura

El sistema incluye:
- **Django REST Framework** para APIs
- **PostgreSQL** para base de datos (configurable)
- **Redis** para caché y Celery
- **Docker** para containerización
- **Webhooks** para integración externa

## 📋 Modelos

### ChatRoom
Salas de chat donde se envían los mensajes.

### Message  
Mensajes individuales con soporte para diferentes tipos (texto, imagen, archivo).

### WebhookEvent
Registro de todos los eventos de webhook recibidos.

### WebhookSubscription
Suscripciones para notificar a URLs externas sobre eventos.

## 🔗 Endpoints Principales

### Webhooks
- `POST /webhook/receive/` - Recibir webhooks de chat

### API REST
- `GET/POST /api/chat-rooms/` - Gestionar salas de chat
- `GET/POST /api/messages/` - Gestionar mensajes  
- `GET /api/chat-rooms/{id}/messages/` - Mensajes de una sala específica
- `POST /api/send-message/` - Enviar mensaje directamente
- `GET /api/webhook-events/` - Ver eventos de webhook

### Interfaz
- `GET /test/` - Página de prueba interactiva
- `GET /admin/` - Panel de administración Django

## 🚀 Instalación y Uso

### 1. Clonar y configurar
```bash
cd backend_webhook
```

### 2. Iniciar servicios
```bash
# Construir containers
docker-compose build

# Crear proyecto Django (si no existe)
docker-compose run --rm web django-admin startproject backend_wh .

# Iniciar servicios
docker-compose up -d

# Verificar que estén ejecutándose
docker-compose ps
```

### 3. Configurar base de datos
```bash
# Crear migraciones
docker-compose exec web python manage.py makemigrations

# Aplicar migraciones  
docker-compose exec web python manage.py migrate

# Crear superusuario (opcional)
docker-compose exec web python manage.py createsuperuser
```

### 4. Acceder a la aplicación
- **Aplicación**: http://localhost:8001
- **Página de prueba**: http://localhost:8001/test/
- **Admin Django**: http://localhost:8001/admin/
- **API**: http://localhost:8001/api/

## 🧪 Ejemplos de Uso

### Crear sala de chat
```bash
curl -X POST http://localhost:8001/api/chat-rooms/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Sala Principal", 
    "description": "Sala para chat general"
  }'
```

### Enviar webhook de mensaje
```bash
curl -X POST http://localhost:8001/webhook/receive/ \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "message_received",
    "chat_room_id": 1,
    "sender_name": "Juan Pérez",
    "sender_email": "juan@example.com",
    "message_content": "¡Hola a todos!",
    "message_type": "text",
    "metadata": {
      "priority": "normal",
      "client": "web"
    }
  }'
```

### Webhook de usuario que se une
```bash
curl -X POST http://localhost:8001/webhook/receive/ \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "user_joined",
    "chat_room_id": 1,
    "sender_name": "María García",
    "sender_email": "maria@example.com",
    "metadata": {
      "user_id": 123,
      "join_time": "2024-01-15T10:30:00Z"
    }
  }'
```

### Obtener mensajes de una sala
```bash
curl http://localhost:8001/api/chat-rooms/1/messages/
```

## 🎮 Script de Demostración

Ejecuta el script de ejemplo para ver una simulación completa:

```bash
# Instalar requests si no lo tienes
pip install requests

# Ejecutar demostración
python webhook_example.py
```

El script:
1. ✅ Crea una sala de chat
2. 👋 Simula usuarios uniéndose
3. 💬 Envía varios mensajes
4. ⌨️ Simula eventos de escritura
5. 📸 Envía diferentes tipos de contenido
6. 📋 Muestra los resultados

## 🔧 Configuración

### Variables de Entorno (.env)
```env
SECRET_KEY=tu-clave-secreta-aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DATABASE_URL=postgresql://postgres:password@db:5432/backend_db
REDIS_URL=redis://redis:6379/0
```

### Puertos
- **Web**: 8001 → 8000 (Django)
- **DB**: 5433 → 5432 (PostgreSQL)
- **Redis**: 6379 → 6379 (Redis)

## 📊 Tipos de Eventos Webhook

| Evento | Descripción | Campos Requeridos |
|--------|-------------|-------------------|
| `message_received` | Nuevo mensaje en el chat | `message_content` |
| `user_joined` | Usuario se une a la sala | `sender_name` |
| `user_left` | Usuario abandona la sala | `sender_name` |
| `typing_start` | Usuario comienza a escribir | `sender_name` |
| `typing_stop` | Usuario deja de escribir | `sender_name` |
| `custom` | Evento personalizado | Según necesidad |

## 📱 Tipos de Mensaje

- **text**: Mensaje de texto plano
- **image**: Imagen o foto
- **file**: Archivo adjunto  
- **webhook**: Mensaje generado por webhook

## 🔒 Seguridad

Para producción, considera:

1. **Autenticación**: Implementar tokens API o JWT
2. **HTTPS**: Usar certificados SSL/TLS
3. **Rate Limiting**: Limitar requests por IP
4. **Validación**: Verificar firmas de webhook
5. **CORS**: Configurar orígenes permitidos específicos

### Ejemplo con autenticación por token:
```python
# En settings.py
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}
```

## 🐛 Resolución de Problemas

### Puerto ocupado
Si obtienes error de puerto ocupado:
```bash
# Cambiar puerto en docker-compose.yml
ports:
  - "8002:8000"  # En lugar de 8001:8000
```

### Problemas de base de datos
```bash
# Reiniciar servicios
docker-compose down
docker-compose up -d

# Ver logs
docker-compose logs db
docker-compose logs web
```

### Resetear base de datos
```bash
# Eliminar volúmenes
docker-compose down -v
docker-compose up -d

# Re-ejecutar migraciones
docker-compose exec web python manage.py migrate
```

## 📝 Comandos Útiles

```bash
# Ver logs en tiempo real
docker-compose logs -f web

# Acceder al shell de Django
docker-compose exec web python manage.py shell

# Acceder a PostgreSQL
docker-compose exec db psql -U postgres -d backend_db

# Crear nueva app Django
docker-compose exec web python manage.py startapp nueva_app

# Ejecutar tests
docker-compose exec web python manage.py test

# Recopilar archivos estáticos
docker-compose exec web python manage.py collectstatic
```

## 🎯 Próximas Funcionalidades

- [ ] **WebSocket** para mensajes en tiempo real
- [ ] **Autenticación JWT** para APIs
- [ ] **Rate limiting** por IP/usuario  
- [ ] **Notificaciones push** a suscriptores
- [ ] **Moderación** de mensajes automática
- [ ] **Archivos multimedia** con almacenamiento en S3
- [ ] **Métricas** y analytics de chat
- [ ] **Tests unitarios** completos

## 📄 Licencia

MIT License - Ver archivo LICENSE para más detalles.

---

¡Happy Coding! 🚀✨