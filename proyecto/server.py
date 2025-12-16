import json
import os
import mimetypes
from wsgiref.simple_server import make_server

# --- CONFIGURACIÓN ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, 'static')

# --- DATOS EN MEMORIA (API) ---
equipos = [
    {"id": 1, "nombre": "Real Madrid", "ciudad": "Madrid", "nivelAtaque": 10, "nivelDefensa": 9},
    {"id": 2, "nombre": "Barcelona", "ciudad": "Barcelona", "nivelAtaque": 9, "nivelDefensa": 8},
    {"id": 3, "nombre": "Melgar", "ciudad": "Arequipa", "nivelAtaque": 5, "nivelDefensa": 4}
]

# --- UTILIDADES ---

def response_json(start_response, status, data):
    """Responde con JSON."""
    body = json.dumps(data).encode('utf-8')
    headers = [('Content-Type', 'application/json'), ('Content-Length', str(len(body)))]
    start_response(status, headers)
    return [body]

def response_file(start_response, filepath):
    """Responde con un archivo estático y su MIME type correcto."""
    try:
        # Abrir archivo en modo binario
        with open(filepath, 'rb') as f:
            content = f.read()
        
        # Adivinar el tipo de archivo (text/html, text/css, etc.)
        mime_type, _ = mimetypes.guess_type(filepath)
        if mime_type is None:
            mime_type = 'application/octet-stream'

        headers = [('Content-Type', mime_type), ('Content-Length', str(len(content)))]
        start_response('200 OK', headers)
        return [content]
    except IOError:
        return response_error(start_response, '404 Not Found', 'Archivo no encontrado')

def response_error(start_response, status, message):
    """Respuesta de error genérica."""
    return response_json(start_response, status, {'error': message})

# --- LÓGICA PRINCIPAL ---

def application(environ, start_response):
    method = environ['REQUEST_METHOD']
    path = environ.get('PATH_INFO', '')

    # 1. RUTAS DE LA API (/equipos)
    if path.startswith('/equipos'):
        path_parts = path.strip('/').split('/') # ['', 'equipos', '1'] -> ['equipos', '1']
        
        # A) Listar todos (GET /equipos)
        if len(path_parts) == 1 and method == 'GET':
            return response_json(start_response, '200 OK', equipos)

        # B) Registrar equipo (POST /equipos)
        elif len(path_parts) == 1 and method == 'POST':
            try:
                size = int(environ.get('CONTENT_LENGTH', 0))
                body_bytes = environ['wsgi.input'].read(size)
                data = json.loads(body_bytes)

                # Crear ID incremental
                new_id = (equipos[-1]['id'] + 1) if equipos else 1
                
                nuevo_equipo = {
                    "id": new_id,
                    "nombre": data['nombre'],
                    "ciudad": data['ciudad'],
                    "nivelAtaque": data['nivelAtaque'],
                    "nivelDefensa": data['nivelDefensa']
                }
                equipos.append(nuevo_equipo)
                return response_json(start_response, '201 Created', nuevo_equipo)
            except Exception as e:
                return response_error(start_response, '400 Bad Request', 'JSON invalido o datos faltantes')

        # C) Consultar por ID (GET /equipos/<id>)
        elif len(path_parts) == 2 and path_parts[1].isdigit() and method == 'GET':
            team_id = int(path_parts[1])
            equipo = next((e for e in equipos if e['id'] == team_id), None)
            if equipo:
                return response_json(start_response, '200 OK', equipo)
            return response_error(start_response, '404 Not Found', 'Equipo no encontrado')

    # 2. RUTAS DE ARCHIVOS ESTÁTICOS
    # Si la ruta es "/" devolvemos index.html, si no, buscamos el archivo
    filename = 'index.html' if path == '/' else path.lstrip('/')
    
    # Construir ruta completa del sistema de archivos
    filepath = os.path.join(STATIC_DIR, filename)

    # Medida de seguridad básica: evitar que salgan de la carpeta static (../)
    if os.path.commonpath([BASE_DIR, os.path.abspath(filepath)]).startswith(BASE_DIR):
        if os.path.exists(filepath) and os.path.isfile(filepath):
            return response_file(start_response, filepath)

    # 3. SI NADA COINCIDE -> 404
    return response_error(start_response, '404 Not Found', 'Recurso no encontrado')

if __name__ == '__main__':
    port = 8000
    print(f"Servidor corriendo en http://localhost:{port}")
    server = make_server('', port, application)
    server.serve_forever()