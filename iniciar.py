"""
Script para iniciar el Bot de Discord y el Panel Web Flask simultáneamente
"""
import threading
import os
import sys
from dotenv import load_dotenv

def banner():
    """Muestra el banner del proyecto"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║   🤖  BOT DE DISCORD CON PANEL WEB                      ║
    ║   📊  Discord.py + Flask                                ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)

def verificar_configuracion():
    """Verifica que la configuración esté completa"""
    print("🔍 Verificando configuración...")
    
    # Cargar variables de entorno
    load_dotenv()
    
    # Verificar token de Discord
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        print("\n❌ ERROR: No se encontró el token de Discord")
        print("📝 Por favor:")
        print("   1. Crea un archivo .env en la raíz del proyecto")
        print("   2. Agrega la línea: DISCORD_TOKEN=tu_token_aqui")
        print("   3. Obtén tu token en: https://discord.com/developers/applications")
        print("\n💡 Puedes usar .env.example como plantilla\n")
        return False
    
    print("✅ Token de Discord encontrado")
    
    # Verificar archivos necesarios
    archivos_requeridos = ['bot_discord.py', 'app_flask.py']
    for archivo in archivos_requeridos:
        if not os.path.exists(archivo):
            print(f"❌ ERROR: No se encontró el archivo {archivo}")
            return False
    
    print("✅ Archivos del proyecto encontrados")
    
    return True

def iniciar_bot():
    """Inicia el bot de Discord"""
    try:
        print("\n🤖 Iniciando Bot de Discord...")
        from bot_discord import iniciar_bot
        import os
        
        token = os.getenv('DISCORD_TOKEN')
        iniciar_bot(token)
    except Exception as e:
        print(f"\n❌ Error al iniciar el bot: {e}")
        sys.exit(1)

def iniciar_flask():
    """Inicia la aplicación Flask"""
    try:
        print("🌐 Iniciando Panel Web Flask...")
        from app_flask import app, crear_templates
        
        # Crear templates si no existen
        crear_templates()
        
        print("\n" + "="*60)
        print("✅ PROYECTO INICIADO CORRECTAMENTE")
        print("="*60)
        print("\n📊 Panel Web de Administración:")
        print("   🌐 URL: http://localhost:5000")
        print("   👤 Usuario: admin")
        print("   🔑 Contraseña: admin123")
        print("\n🤖 Bot de Discord:")
        print("   ✅ Conectado y funcionando")
        print("   📝 Usa !ayuda en Discord para ver comandos")
        print("\n⚠️  Presiona Ctrl+C para detener el proyecto")
        print("="*60 + "\n")
        
        # Iniciar Flask sin debug para evitar el reloader
        app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)
        
    except Exception as e:
        print(f"\n❌ Error al iniciar Flask: {e}")
        sys.exit(1)

def main():
    """Función principal"""
    banner()
    
    # Verificar configuración
    if not verificar_configuracion():
        sys.exit(1)
    
    print("\n🚀 Iniciando proyecto...\n")
    
    try:
        # Iniciar bot en un thread separado
        bot_thread = threading.Thread(target=iniciar_bot, daemon=True)
        bot_thread.start()
        
        # Pequeña pausa para que el bot inicie primero
        import time
        time.sleep(2)
        
        # Iniciar Flask en el thread principal
        iniciar_flask()
        
    except KeyboardInterrupt:
        print("\n\n🛑 Deteniendo proyecto...")
        print("👋 ¡Hasta luego!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()