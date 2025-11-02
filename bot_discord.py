import discord
from discord.ext import commands
import json
import os
from datetime import datetime
import asyncio

# Configuración del bot
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Archivo para almacenar datos
DATA_FILE = 'bot_data.json'

def cargar_datos():
    """Carga los datos del archivo JSON"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'mensajes_totales': 0,
        'comandos_ejecutados': 0,
        'usuarios_activos': [],
        'logs': []
    }

def guardar_datos(datos):
    """Guarda los datos en el archivo JSON"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

def agregar_log(accion, usuario, detalle=''):
    """Agrega un registro de log"""
    datos = cargar_datos()
    log_entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'accion': accion,
        'usuario': usuario,
        'detalle': detalle
    }
    datos['logs'].append(log_entry)
    # Mantener solo los últimos 100 logs
    datos['logs'] = datos['logs'][-100:]
    guardar_datos(datos)

@bot.event
async def on_ready():
    """Evento que se ejecuta cuando el bot está listo"""
    print(f'{bot.user} se ha conectado a Discord!')
    print(f'ID: {bot.user.id}')
    print('------')
    agregar_log('Bot iniciado', str(bot.user), f'Conectado a {len(bot.guilds)} servidores')
    
    # Cambiar el estado del bot
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="!ayuda para comandos"
        )
    )

@bot.event
async def on_message(message):
    """Evento que se ejecuta con cada mensaje"""
    if message.author.bot:
        return
    
    # Actualizar estadísticas
    datos = cargar_datos()
    datos['mensajes_totales'] += 1
    
    # Registrar usuario activo
    user_id = str(message.author.id)
    if user_id not in datos['usuarios_activos']:
        datos['usuarios_activos'].append(user_id)
    
    guardar_datos(datos)
    
    # Procesar comandos
    await bot.process_commands(message)

@bot.command(name='ayuda')
async def ayuda(ctx):
    """Muestra todos los comandos disponibles"""
    embed = discord.Embed(
        title="📚 Comandos Disponibles",
        description="Lista de todos los comandos del bot",
        color=discord.Color.blue()
    )
    
    comandos_info = [
        ("!ayuda", "Muestra este mensaje de ayuda"),
        ("!ping", "Verifica la latencia del bot"),
        ("!info", "Información sobre el servidor"),
        ("!stats", "Estadísticas del bot"),
        ("!encuesta", "Crea una encuesta rápida"),
        ("!recordatorio", "Crea un recordatorio (ej: !recordatorio 10s Mensaje)"),
        ("!avatar", "Muestra el avatar de un usuario"),
        ("!serverinfo", "Información detallada del servidor")
    ]
    
    for nombre, descripcion in comandos_info:
        embed.add_field(name=nombre, value=descripcion, inline=False)
    
    embed.set_footer(text="Bot creado con Discord.py y Flask")
    await ctx.send(embed=embed)
    
    datos = cargar_datos()
    datos['comandos_ejecutados'] += 1
    guardar_datos(datos)
    agregar_log('Comando ejecutado', str(ctx.author), '!ayuda')

@bot.command(name='ping')
async def ping(ctx):
    """Muestra la latencia del bot"""
    latencia = round(bot.latency * 1000)
    
    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"Latencia: {latencia}ms",
        color=discord.Color.green() if latencia < 100 else discord.Color.orange()
    )
    
    await ctx.send(embed=embed)
    
    datos = cargar_datos()
    datos['comandos_ejecutados'] += 1
    guardar_datos(datos)
    agregar_log('Comando ejecutado', str(ctx.author), f'!ping - {latencia}ms')

@bot.command(name='stats')
async def stats(ctx):
    """Muestra estadísticas del bot"""
    datos = cargar_datos()
    
    embed = discord.Embed(
        title="📊 Estadísticas del Bot",
        color=discord.Color.purple()
    )
    
    embed.add_field(
        name="Mensajes Totales",
        value=f"{datos['mensajes_totales']:,}",
        inline=True
    )
    embed.add_field(
        name="Comandos Ejecutados",
        value=f"{datos['comandos_ejecutados']:,}",
        inline=True
    )
    embed.add_field(
        name="Usuarios Activos",
        value=f"{len(datos['usuarios_activos'])}",
        inline=True
    )
    embed.add_field(
        name="Servidores",
        value=f"{len(bot.guilds)}",
        inline=True
    )
    embed.add_field(
        name="Usuarios Totales",
        value=f"{len(bot.users)}",
        inline=True
    )
    
    await ctx.send(embed=embed)
    
    datos['comandos_ejecutados'] += 1
    guardar_datos(datos)
    agregar_log('Comando ejecutado', str(ctx.author), '!stats')

@bot.command(name='encuesta')
async def encuesta(ctx, *, pregunta):
    """Crea una encuesta rápida con reacciones"""
    embed = discord.Embed(
        title="📊 Encuesta",
        description=pregunta,
        color=discord.Color.gold()
    )
    embed.set_footer(text=f"Encuesta creada por {ctx.author.name}")
    
    mensaje = await ctx.send(embed=embed)
    
    # Agregar reacciones
    await mensaje.add_reaction('👍')
    await mensaje.add_reaction('👎')
    await mensaje.add_reaction('🤷')
    
    datos = cargar_datos()
    datos['comandos_ejecutados'] += 1
    guardar_datos(datos)
    agregar_log('Comando ejecutado', str(ctx.author), f'!encuesta - {pregunta[:50]}')

@bot.command(name='recordatorio')
async def recordatorio(ctx, tiempo: str, *, mensaje: str):
    """Crea un recordatorio (ej: !recordatorio 10s Revisar algo)"""
    # Parsear el tiempo
    unidades = {'s': 1, 'm': 60, 'h': 3600}
    try:
        cantidad = int(tiempo[:-1])
        unidad = tiempo[-1].lower()
        
        if unidad not in unidades:
            await ctx.send("❌ Formato incorrecto. Usa s (segundos), m (minutos) o h (horas)")
            return
        
        segundos = cantidad * unidades[unidad]
        
        if segundos > 86400:  # 24 horas máximo
            await ctx.send("❌ El tiempo máximo es 24 horas")
            return
        
        await ctx.send(f"⏰ Recordatorio configurado para {tiempo}!")
        
        await asyncio.sleep(segundos)
        
        embed = discord.Embed(
            title="⏰ Recordatorio",
            description=mensaje,
            color=discord.Color.red()
        )
        embed.set_footer(text=f"Recordatorio de {ctx.author.name}")
        
        await ctx.send(f"{ctx.author.mention}", embed=embed)
        
        datos = cargar_datos()
        datos['comandos_ejecutados'] += 1
        guardar_datos(datos)
        agregar_log('Comando ejecutado', str(ctx.author), f'!recordatorio - {tiempo}')
        
    except ValueError:
        await ctx.send("❌ Formato incorrecto. Ejemplo: !recordatorio 10s Tu mensaje")

@bot.command(name='avatar')
async def avatar(ctx, miembro: discord.Member = None):
    """Muestra el avatar de un usuario"""
    miembro = miembro or ctx.author
    
    embed = discord.Embed(
        title=f"Avatar de {miembro.name}",
        color=discord.Color.blue()
    )
    embed.set_image(url=miembro.display_avatar.url)
    
    await ctx.send(embed=embed)
    
    datos = cargar_datos()
    datos['comandos_ejecutados'] += 1
    guardar_datos(datos)
    agregar_log('Comando ejecutado', str(ctx.author), '!avatar')

@bot.command(name='serverinfo')
async def serverinfo(ctx):
    """Muestra información detallada del servidor"""
    guild = ctx.guild
    
    embed = discord.Embed(
        title=f"Información de {guild.name}",
        color=discord.Color.blue()
    )
    
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    
    embed.add_field(name="ID del Servidor", value=guild.id, inline=True)
    embed.add_field(name="Dueño", value=guild.owner.mention, inline=True)
    embed.add_field(name="Creado el", value=guild.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="Miembros", value=guild.member_count, inline=True)
    embed.add_field(name="Canales de Texto", value=len(guild.text_channels), inline=True)
    embed.add_field(name="Canales de Voz", value=len(guild.voice_channels), inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    embed.add_field(name="Emojis", value=len(guild.emojis), inline=True)
    
    await ctx.send(embed=embed)
    
    datos = cargar_datos()
    datos['comandos_ejecutados'] += 1
    guardar_datos(datos)
    agregar_log('Comando ejecutado', str(ctx.author), '!serverinfo')

@bot.event
async def on_command_error(ctx, error):
    """Maneja errores de comandos"""
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Falta un argumento requerido. Usa !ayuda para ver cómo usar el comando.")
    elif isinstance(error, commands.CommandNotFound):
        await ctx.send(f"❌ Comando no encontrado. Usa !ayuda para ver los comandos disponibles.")
    else:
        await ctx.send(f"❌ Ocurrió un error: {str(error)}")
        print(f"Error: {error}")

def iniciar_bot(token):
    """Inicia el bot con el token proporcionado"""
    bot.run(token)

if __name__ == '__main__':
    # Lee el token desde una variable de entorno o archivo config
    TOKEN = os.getenv('DISCORD_TOKEN')
    
    if not TOKEN:
        print("❌ Error: No se encontró el token de Discord.")
        print("Crea un archivo .env con tu token o configura la variable de entorno DISCORD_TOKEN")
    else:
        iniciar_bot(TOKEN)