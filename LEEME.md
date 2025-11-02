# 🤖 Bot de Discord con Panel Web de Administración

## 📋 Descripción del Proyecto

Este proyecto integra **Discord.py** y **Flask** para crear un bot de Discord completamente funcional con un panel web de administración. El sistema permite monitorear estadísticas en tiempo real, revisar logs de actividad, y configurar el bot desde una interfaz web intuitiva.

### Características Principales

- **Bot de Discord funcional** con múltiples comandos útiles
- **Panel web de administración** con Flask
- **Estadísticas en tiempo real** de mensajes y comandos
- **Sistema de logs** para monitorear actividad
- **Sistema de autenticación** para el panel web
- **Persistencia de datos** en formato JSON
- **Interfaz moderna** con diseño responsive

---

## Funcionalidades del Bot de Discord

### Comandos Disponibles

| Comando | Descripción | Ejemplo |
|---------|-------------|---------|
| `!ayuda` | Muestra todos los comandos disponibles | `!ayuda` |
| `!ping` | Verifica la latencia del bot | `!ping` |
| `!stats` | Muestra estadísticas del bot | `!stats` |
| `!encuesta` | Crea una encuesta con reacciones | `!encuesta ¿Les gusta el proyecto?` |
| `!recordatorio` | Crea un recordatorio programado | `!recordatorio 10s Revisar código` |
| `!avatar` | Muestra el avatar de un usuario | `!avatar @usuario` |
| `!serverinfo` | Información detallada del servidor | `!serverinfo` |

### Características del Bot

1. **Monitoreo de Mensajes**: Registra todos los mensajes para estadísticas
2. **Registro de Usuarios Activos**: Lleva un conteo de usuarios únicos
3. **Sistema de Logs**: Registra cada acción importante
4. **Embeds Personalizados**: Respuestas visuales atractivas
5. **Manejo de Errores**: Respuestas claras ante comandos incorrectos
6. **Estado Personalizado**: Muestra el prefijo de comandos

---

## Funcionalidades del Panel Web (Flask)

### Páginas Disponibles

1. **Login** (`/login`)
   - Sistema de autenticación seguro
   - Contraseña configurable

2. **Dashboard** (`/dashboard`)
   - Estadísticas en tiempo real
   - Mensajes totales, comandos ejecutados, usuarios activos
   - Logs recientes de actividad

3. **Logs** (`/logs`)
   - Historial completo de logs
   - Función para limpiar logs
   - Vista filtrada y ordenada

4. **Configuración** (`/configuracion`)
   - Cambiar prefijo de comandos
   - Modificar contraseña de administrador
   - Configuraciones personalizadas

### API Endpoints

- `GET /api/stats` - Obtiene estadísticas en formato JSON
- `POST /api/clear_logs` - Limpia el historial de logs

---

## Instalación

### Requisitos Previos

- Python 3.8 o superior
- Una cuenta de Discord
- Token de bot de Discord (obtenerlo en [Discord Developer Portal](https://discord.com/developers/applications))

### Pasos de Instalación

1. **Clonar o descargar el proyecto**

2. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

3. **Configurar el bot de Discord**:

   Crea un archivo `.env` en la raíz del proyecto:
```
DISCORD_TOKEN=tu_token_aqui
```

   O configura la variable de entorno:
```bash
export DISCORD_TOKEN=tu_token_aqui
```

4. **Obtener tu token de Discord**:
   - Ve a [Discord Developer Portal](https://discord.com/developers/applications)
   - Crea una nueva aplicación
   - Ve a la sección "Bot"
   - Copia el token
   - **IMPORTANTE**: Activa los "Privileged Gateway Intents":
     - MESSAGE CONTENT INTENT
     - SERVER MEMBERS INTENT

5. **Invitar el bot a tu servidor**:
   - En Developer Portal, ve a OAuth2 > URL Generator
   - Selecciona los scopes: `bot`
   - Selecciona los permisos: `Send Messages`, `Read Messages`, `Embed Links`, `Add Reactions`
   - Usa la URL generada para invitar el bot

---

## Uso

### Iniciar el Bot de Discord

```bash
python bot_discord.py
```

### Iniciar el Panel Web

En otra terminal:
```bash
python app_flask.py
```

Accede al panel en: http://localhost:5000

**Credenciales por defecto**:
- Usuario: admin (cualquier cosa en el campo usuario)
- Contraseña: `admin123`

### Ejecutar Ambos Simultáneamente

Puedes crear un script `iniciar.py`:

```python
import threading
from bot_discord import iniciar_bot
from app_flask import app
import os

def run_bot():
    token = os.getenv('DISCORD_TOKEN')
    iniciar_bot(token)

def run_flask():
    app.run(debug=False, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    # Iniciar bot en un thread
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.start()
    
    # Iniciar Flask en el thread principal
    run_flask()
```

---

## Estructura del Proyecto

```
proyecto/
│
├── bot_discord.py          # Bot de Discord principal
├── app_flask.py            # Aplicación Flask
├── requirements.txt        # Dependencias del proyecto
├── LEEME.md               # Este archivo
├── .env                   # Variables de entorno (crear manualmente)
│
├── templates/             # Templates HTML (se crean automáticamente)
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── logs.html
│   └── configuracion.html
│
├── bot_data.json         # Datos del bot (se crea automáticamente)
└── config.json           # Configuración (se crea automáticamente)
```

---

## Configuración

### Archivos de Configuración

1. **bot_data.json**: Almacena estadísticas y logs
```json
{
    "mensajes_totales": 0,
    "comandos_ejecutados": 0,
    "usuarios_activos": [],
    "logs": []
}
```

2. **config.json**: Configuración del sistema
```json
{
    "admin_password": "admin123",
    "bot_status": "online",
    "prefix": "!",
    "configuraciones": {}
}
```

---

## Seguridad

### Recomendaciones

1. **Cambiar la contraseña por defecto** inmediatamente después de la instalación
2. **Mantener el archivo .env seguro** y nunca subirlo a repositorios públicos
3. **Usar HTTPS** en producción para el panel web
4. **Cambiar la clave secreta de Flask** en `app_flask.py`:
```python
app.secret_key = 'tu_clave_secreta_muy_compleja_aqui'
```

---

## Librerías Utilizadas

### Discord.py (Principal)
- **Versión**: 2.3.2
- **Funcionalidades usadas**:
  - `commands.Bot`: Clase principal del bot
  - `discord.Embed`: Mensajes embebidos
  - `@bot.event`: Decorador para eventos
  - `@bot.command`: Decorador para comandos
  - `Intents`: Configuración de permisos
  - Manejo asíncrono con `async/await`

### Flask (Principal)
- **Versión**: 3.0.0
- **Funcionalidades usadas**:
  - `@app.route`: Definición de rutas
  - `render_template`: Renderizado de templates HTML
  - `jsonify`: Respuestas JSON
  - `session`: Manejo de sesiones
  - `request`: Manejo de peticiones HTTP
  - Decoradores personalizados para autenticación

### Otras Librerías
- **python-dotenv**: Gestión de variables de entorno
- **json**: Persistencia de datos
- **asyncio**: Programación asíncrona

---

## Casos de Uso

1. **Comunidades de Discord**: Gestionar y monitorear actividad de servidores
2. **Educación**: Enseñar programación con bots interactivos
3. **Automatización**: Recordatorios, encuestas y notificaciones
4. **Administración**: Panel centralizado para múltiples servidores

---

## Solución de Problemas

### El bot no se conecta
- Verifica que el token sea correcto
- Asegúrate de tener los intents activados en Discord Developer Portal

### El panel web no carga
- Verifica que el puerto 5000 esté disponible
- Revisa que Flask esté instalado correctamente

### Error de permisos en Discord
- Revisa que el bot tenga permisos de enviar mensajes
- Verifica que los intents estén configurados

---
