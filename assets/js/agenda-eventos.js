// agenda-eventos.js — DATOS de la agenda, sin lógica.
//
// Eventos oficiales del calendario de docs/agenda.md. Los lee
// assets/js/custom.js (initCalendar) desde window.URUKAIS_AGENDA_EVENTOS;
// la lista de eventos que el lector añade en su navegador sigue viva en
// localStorage ('mis_eventos_urukais') y no se toca desde aquí.
//
// Se edita a mano: al cambiar la agenda real, actualiza también las fechas
// (las de abajo son las que había cuando los datos se separaron de la lógica
// y ya han pasado). Añade o quita entradas; no borres el array entero.
window.URUKAIS_AGENDA_EVENTOS = [
  { title: 'Taller: Tu primer portfolio', date: '2026-11-15', color: '#a78bfa' },
  { title: 'Directo: Entrevistas técnicas', date: '2026-12-20', color: '#22d3ee' },
  { title: 'Charla: Introducción', date: '2026-10-01', color: '#16a34a' },
  { title: 'Reto Semanal #1', date: '2026-10-18', color: '#f59e0b' },
  { title: 'Reto Semanal #2', date: '2026-10-25', color: '#f59e0b' },
  { title: 'Reto Semanal #3', date: '2026-11-01', color: '#f59e0b' },
  { title: 'Reto Semanal #4', date: '2026-11-08', color: '#f59e0b' },
  { title: 'Reto Semanal #5', date: '2026-11-15', color: '#f59e0b' }
];
