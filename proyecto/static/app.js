async function cargarEquipos() {
    const response = await fetch('/equipos');
    const equipos = await response.json();
    const lista = document.getElementById('lista');
    lista.innerHTML = '';
    equipos.forEach(eq => {
        const li = document.createElement('li');
        li.textContent = `${eq.nombre} (${eq.ciudad}) - Ataque: ${eq.nivelAtaque}`;
        lista.appendChild(li);
    });
}