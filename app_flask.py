from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import json
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta_aqui_cambiar_en_produccion'

# Archivo de datos del bot
DATA_FILE = 'bot_data.json'
CONFIG_FILE = 'config.json'

def cargar_datos():
    """Carga los datos del bot"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'mensajes_totales': 0,
        'comandos_ejecutados': 0,
        'usuarios_activos': [],
        'logs': []
    }

def cargar_config():
    """Carga la configuración"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'admin_password': 'admin123',
        'bot_status': 'online',
        'prefix': '!',
        'configuraciones': {}
    }

def guardar_config(config):
    """Guarda la configuración"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)

def login_requerido(f):
    """Decorador para proteger rutas que requieren login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    """Página principal - redirige al dashboard o login"""
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if request.method == 'POST':
        password = request.form.get('password')
        config = cargar_config()
        
        if password == config['admin_password']:
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Contraseña incorrecta')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Cerrar sesión"""
    session.pop('logged_in', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_requerido
def dashboard():
    """Dashboard principal con estadísticas"""
    datos = cargar_datos()
    config = cargar_config()
    
    # Obtener los últimos logs
    logs_recientes = datos['logs'][-10:]
    logs_recientes.reverse()  # Más recientes primero
    
    return render_template('dashboard.html', 
                         datos=datos, 
                         config=config,
                         logs=logs_recientes)

@app.route('/logs')
@login_requerido
def logs():
    """Página de logs completos"""
    datos = cargar_datos()
    todos_logs = datos['logs'].copy()
    todos_logs.reverse()  # Más recientes primero
    
    return render_template('logs.html', logs=todos_logs)

@app.route('/configuracion', methods=['GET', 'POST'])
@login_requerido
def configuracion():
    """Página de configuración"""
    if request.method == 'POST':
        config = cargar_config()
        
        # Actualizar configuraciones
        config['prefix'] = request.form.get('prefix', '!')
        nueva_password = request.form.get('admin_password')
        
        if nueva_password:
            config['admin_password'] = nueva_password
        
        guardar_config(config)
        
        return render_template('configuracion.html', 
                             config=config, 
                             mensaje='Configuración guardada exitosamente')
    
    config = cargar_config()
    return render_template('configuracion.html', config=config)

@app.route('/api/stats')
@login_requerido
def api_stats():
    """API endpoint para obtener estadísticas en tiempo real"""
    datos = cargar_datos()
    return jsonify(datos)

@app.route('/api/clear_logs', methods=['POST'])
@login_requerido
def api_clear_logs():
    """API endpoint para limpiar los logs"""
    datos = cargar_datos()
    datos['logs'] = []
    
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)
    
    return jsonify({'success': True, 'mensaje': 'Logs limpiados exitosamente'})

@app.template_filter('formato_fecha')
def formato_fecha(fecha_str):
    """Filtro para formatear fechas"""
    try:
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d %H:%M:%S')
        return fecha.strftime('%d/%m/%Y %H:%M:%S')
    except:
        return fecha_str

def crear_templates():
    """Crea los archivos HTML templates si no existen"""
    templates_dir = 'templates'
    os.makedirs(templates_dir, exist_ok=True)
    
    # Template base
    base_html = '''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Bot Discord Panel{% endblock %}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .navbar {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 1rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .navbar a {
            color: white;
            text-decoration: none;
            margin: 0 1rem;
            font-weight: 500;
        }
        .navbar a:hover { text-decoration: underline; }
        .container {
            max-width: 1200px;
            margin: 2rem auto;
            padding: 0 1rem;
        }
        .card {
            background: white;
            border-radius: 10px;
            padding: 2rem;
            margin: 1rem 0;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin: 1rem 0;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 1.5rem;
            border-radius: 10px;
            text-align: center;
        }
        .stat-card h3 { font-size: 2rem; margin: 0.5rem 0; }
        .stat-card p { opacity: 0.9; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 1rem 0;
        }
        th, td {
            padding: 0.75rem;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #667eea;
            color: white;
        }
        .btn {
            background: #667eea;
            color: white;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 5px;
            cursor: pointer;
            font-size: 1rem;
            text-decoration: none;
            display: inline-block;
        }
        .btn:hover { background: #5568d3; }
        .btn-danger { background: #e74c3c; }
        .btn-danger:hover { background: #c0392b; }
        input[type="text"], input[type="password"] {
            width: 100%;
            padding: 0.75rem;
            margin: 0.5rem 0;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 1rem;
        }
        .alert {
            padding: 1rem;
            border-radius: 5px;
            margin: 1rem 0;
        }
        .alert-success { background: #d4edda; color: #155724; }
        .alert-error { background: #f8d7da; color: #721c24; }
    </style>
</head>
<body>
    {% if 'logged_in' in session %}
    <nav class="navbar">
        <div>
            <a href="{{ url_for('dashboard') }}" style="font-size: 1.2rem; font-weight: bold;">🤖 Bot Panel</a>
        </div>
        <div>
            <a href="{{ url_for('dashboard') }}">Dashboard</a>
            <a href="{{ url_for('logs') }}">Logs</a>
            <a href="{{ url_for('configuracion') }}">Configuración</a>
            <a href="{{ url_for('logout') }}">Cerrar Sesión</a>
        </div>
    </nav>
    {% endif %}
    
    <div class="container">
        {% block content %}{% endblock %}
    </div>
</body>
</html>'''
    
    # Login template
    login_html = '''{% extends "base.html" %}
{% block title %}Login - Bot Panel{% endblock %}
{% block content %}
<div class="card" style="max-width: 400px; margin: 5rem auto;">
    <h1 style="text-align: center; margin-bottom: 2rem;">🔐 Login</h1>
    {% if error %}
    <div class="alert alert-error">{{ error }}</div>
    {% endif %}
    <form method="POST">
        <input type="password" name="password" placeholder="Contraseña" required>
        <button type="submit" class="btn" style="width: 100%; margin-top: 1rem;">Iniciar Sesión</button>
    </form>
    <p style="text-align: center; margin-top: 1rem; color: #666;">
        Contraseña por defecto: admin123
    </p>
</div>
{% endblock %}'''
    
    # Dashboard template
    dashboard_html = '''{% extends "base.html" %}
{% block title %}Dashboard{% endblock %}
{% block content %}
<div class="card">
    <h1>📊 Dashboard - Estadísticas del Bot</h1>
    
    <div class="stats-grid">
        <div class="stat-card">
            <p>Mensajes Totales</p>
            <h3>{{ "{:,}".format(datos.mensajes_totales) }}</h3>
        </div>
        <div class="stat-card">
            <p>Comandos Ejecutados</p>
            <h3>{{ "{:,}".format(datos.comandos_ejecutados) }}</h3>
        </div>
        <div class="stat-card">
            <p>Usuarios Activos</p>
            <h3>{{ datos.usuarios_activos|length }}</h3>
        </div>
    </div>
</div>

<div class="card">
    <h2>📝 Logs Recientes</h2>
    {% if logs %}
    <table>
        <thead>
            <tr>
                <th>Fecha</th>
                <th>Acción</th>
                <th>Usuario</th>
                <th>Detalle</th>
            </tr>
        </thead>
        <tbody>
            {% for log in logs %}
            <tr>
                <td>{{ log.timestamp|formato_fecha }}</td>
                <td>{{ log.accion }}</td>
                <td>{{ log.usuario }}</td>
                <td>{{ log.detalle }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    <a href="{{ url_for('logs') }}" class="btn">Ver Todos los Logs</a>
    {% else %}
    <p>No hay logs disponibles</p>
    {% endif %}
</div>
{% endblock %}'''
    
    # Logs template
    logs_html = '''{% extends "base.html" %}
{% block title %}Logs{% endblock %}
{% block content %}
<div class="card">
    <h1>📝 Logs Completos</h1>
    <button onclick="limpiarLogs()" class="btn btn-danger">Limpiar Logs</button>
    
    {% if logs %}
    <table>
        <thead>
            <tr>
                <th>Fecha</th>
                <th>Acción</th>
                <th>Usuario</th>
                <th>Detalle</th>
            </tr>
        </thead>
        <tbody>
            {% for log in logs %}
            <tr>
                <td>{{ log.timestamp|formato_fecha }}</td>
                <td>{{ log.accion }}</td>
                <td>{{ log.usuario }}</td>
                <td>{{ log.detalle }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    {% else %}
    <p>No hay logs disponibles</p>
    {% endif %}
</div>

<script>
function limpiarLogs() {
    if (confirm('¿Estás seguro de que deseas limpiar todos los logs?')) {
        fetch('/api/clear_logs', {
            method: 'POST'
        }).then(response => response.json())
          .then(data => {
              alert(data.mensaje);
              location.reload();
          });
    }
}
</script>
{% endblock %}'''
    
    # Config template
    config_html = '''{% extends "base.html" %}
{% block title %}Configuración{% endblock %}
{% block content %}
<div class="card">
    <h1>⚙️ Configuración</h1>
    
    {% if mensaje %}
    <div class="alert alert-success">{{ mensaje }}</div>
    {% endif %}
    
    <form method="POST">
        <h3>Prefijo de Comandos</h3>
        <input type="text" name="prefix" value="{{ config.prefix }}" required>
        
        <h3 style="margin-top: 2rem;">Cambiar Contraseña de Admin</h3>
        <input type="password" name="admin_password" placeholder="Nueva contraseña (dejar vacío para no cambiar)">
        
        <button type="submit" class="btn" style="margin-top: 1rem;">Guardar Cambios</button>
    </form>
</div>
{% endblock %}'''
    
    # Guardar templates
    with open(f'{templates_dir}/base.html', 'w', encoding='utf-8') as f:
        f.write(base_html)
    with open(f'{templates_dir}/login.html', 'w', encoding='utf-8') as f:
        f.write(login_html)
    with open(f'{templates_dir}/dashboard.html', 'w', encoding='utf-8') as f:
        f.write(dashboard_html)
    with open(f'{templates_dir}/logs.html', 'w', encoding='utf-8') as f:
        f.write(logs_html)
    with open(f'{templates_dir}/configuracion.html', 'w', encoding='utf-8') as f:
        f.write(config_html)

if __name__ == '__main__':
    # Crear templates si no existen
    crear_templates()
    
    # Iniciar aplicación Flask
    print("🌐 Iniciando panel web en http://localhost:5000")
    print("👤 Usuario: admin")
    print("🔑 Contraseña por defecto: admin123")
    app.run(debug=True, host='0.0.0.0', port=5000)