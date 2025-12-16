import json
from wsgiref.simple_server import make_server

libros = [{"id": 1, "titulo": "1984", "autor": "George Orwell", "anio": 1949}]

def application(env, start_resp):
    method, path = env['REQUEST_METHOD'], env.get('PATH_INFO', '').strip('/').split('/')
    
    # Función interna para responder rápido (ahorra líneas repetitivas)
    def reply(status, data):
        start_resp(status, [('Content-Type', 'application/json')])
        return [json.dumps(data).encode('utf-8')]

    # 1. Rutas /libros (GET y POST)
    if len(path) == 1 and path[0] == 'libros':
        if method == 'GET':
            return reply('200 OK', libros)
        elif method == 'POST':
            try:
                # Leer y parsear body
                size = int(env.get('CONTENT_LENGTH', 0))
                body = json.loads(env['wsgi.input'].read(size))
                # Auto-asignar ID
                body['id'] = (libros[-1]['id'] + 1) if libros else 1
                libros.append(body)
                return reply('201 Created', body)
            except: return reply('400 Bad Request', {'error': 'Datos invalidos'})

    # 2. Ruta /libros/<id> (GET)
    elif len(path) == 2 and path[0] == 'libros' and path[1].isdigit():
        libro = next((l for l in libros if l['id'] == int(path[1])), None)
        if libro: return reply('200 OK', libro)

    # 3. Default
    return reply('404 Not Found', {'error': 'No encontrado'})

if __name__ == '__main__':
    print("Servidor en http://localhost:8000/libros")
    make_server('', 8000, application).serve_forever()