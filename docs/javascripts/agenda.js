/* Una misma lista confirmada alimenta el calendario y las listas de la agenda. */
(function () {
  'use strict';

  function fechaValida(valor) {
    if (typeof valor !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(valor)) return false;
    const [ano, mes, dia] = valor.split('-').map(Number);
    const fecha = new Date(ano, mes - 1, dia, 12);
    return fecha.getFullYear() === ano && fecha.getMonth() === mes - 1 && fecha.getDate() === dia;
  }

  function confirmados() {
    const datos = Array.isArray(window.URUKAIS_AGENDA_EVENTOS) ? window.URUKAIS_AGENDA_EVENTOS : [];
    return datos.filter((evento) => evento && evento.confirmado === true &&
      typeof evento.title === 'string' && evento.title.trim() && fechaValida(evento.date));
  }

  function hoyLocal() {
    const ahora = new Date();
    return [ahora.getFullYear(), String(ahora.getMonth() + 1).padStart(2, '0'),
      String(ahora.getDate()).padStart(2, '0')].join('-');
  }

  function fechaLegible(iso) {
    const [ano, mes, dia] = iso.split('-').map(Number);
    return new Intl.DateTimeFormat('es-ES', { day: 'numeric', month: 'long', year: 'numeric' })
      .format(new Date(ano, mes - 1, dia, 12));
  }

  function mensaje(contenedor, texto) {
    const parrafo = document.createElement('p');
    parrafo.className = 'agenda-vacia';
    parrafo.textContent = texto;
    contenedor.appendChild(parrafo);
  }

  function pintar(lista, eventos, vacio) {
    lista.replaceChildren();
    if (!eventos.length) { mensaje(lista, vacio); return; }
    const ul = document.createElement('ul');
    ul.className = 'agenda-lista';
    eventos.forEach((evento) => {
      const item = document.createElement('li');
      item.className = 'agenda-lista__evento';
      const fecha = document.createElement('time');
      fecha.dateTime = evento.date;
      fecha.className = 'agenda-lista__fecha';
      fecha.textContent = fechaLegible(evento.date);
      const contenido = document.createElement('div');
      const titulo = document.createElement('strong');
      titulo.textContent = evento.title;
      contenido.appendChild(titulo);
      if (typeof evento.lugar === 'string' && evento.lugar.trim()) {
        const lugar = document.createElement('p');
        lugar.textContent = evento.lugar;
        contenido.appendChild(lugar);
      }
      if (typeof evento.descripcion === 'string' && evento.descripcion.trim()) {
        const descripcion = document.createElement('p');
        descripcion.textContent = evento.descripcion;
        contenido.appendChild(descripcion);
      }
      item.append(fecha, contenido);
      ul.appendChild(item);
    });
    lista.appendChild(ul);
  }

  let temporizador;
  function iniciarAgenda() {
    clearTimeout(temporizador);
    const proximos = document.getElementById('agenda-proximos');
    const pasados = document.getElementById('agenda-pasados');
    if (!proximos || !pasados) return;
    const hoy = hoyLocal();
    const eventos = confirmados().slice().sort((a, b) => a.date.localeCompare(b.date));
    pintar(proximos, eventos.filter((evento) => evento.date >= hoy), 'No hay eventos confirmados próximamente. Vuelve a consultar la agenda más adelante.');
    pintar(pasados, eventos.filter((evento) => evento.date < hoy).reverse(), 'No hay eventos anteriores confirmados para mostrar.');

    // Una página abierta durante la medianoche actualiza sus listas sin recargar.
    const ahora = new Date();
    const medianoche = new Date(ahora.getFullYear(), ahora.getMonth(), ahora.getDate() + 1);
    temporizador = setTimeout(iniciarAgenda, medianoche.getTime() - ahora.getTime() + 50);
  }

  window.URUKAIS_AGENDA = { confirmados: confirmados };
  if (typeof document$ !== 'undefined') document$.subscribe(iniciarAgenda);
  else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciarAgenda);
  else iniciarAgenda();
})();
