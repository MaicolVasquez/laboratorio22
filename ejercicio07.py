from wsgiref.simple_server import make_server

def application(environ, start_response):
    
    path = environ.get('PATH_INFO', '/')

    if path == '/':
        status = '200 OK'
        response_body = 'Inicio'
    elif path == '/saludo':
        status = '200 OK'
        response_body = 'Hola mundo desde WSGI'
    else:
        status = '404 Not Found'
        response_body = 'Página no encontrada'

    response_headers = [
        ('Content-Type', 'text/plain; charset=utf-8'),
        ('Content-Length', str(len(response_body.encode('utf-8'))))
    ]

    start_response(status, response_headers)

    return [response_body.encode('utf-8')]

if __name__ == '__main__':
    port = 8000
    print(f"Servidor corriendo en http://localhost:{port}/")
    print("Presiona Ctrl+C para detenerlo.")
    
    httpd = make_server('', port, application)
    
    httpd.serve_forever()