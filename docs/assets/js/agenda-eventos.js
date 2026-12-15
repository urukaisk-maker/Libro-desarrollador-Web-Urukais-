// Fuente única de la agenda oficial: las listas y el calendario leen esta lista.
//
// IMPORTANTE: las fechas heredadas de la página y del calendario anterior no
// coinciden entre sí y no se han verificado. Por seguridad ninguna se anuncia
// todavía. Revisa cada evento con el organizador y cambia confirmado a true
// solo cuando la fecha y el título estén confirmados. Elimina duplicados al
// revisarlos. No inventes fechas ni señales que un evento se celebró solo porque
// su fecha ya pasó.
//
// Formato: fecha ISO AAAA-MM-DD (día local, sin hora). La ubicación y la
// descripción son opcionales. Los eventos personales del lector se guardan
// aparte en su navegador y nunca se mezclan con estos datos.
window.URUKAIS_AGENDA_EVENTOS = [
  // Fechas que figuraban en el listado anterior de agenda.md.
  { title: 'Taller: Tu primer portfolio en 2 horas', date: '2026-10-25', lugar: 'YouTube Live', confirmado: false },
  { title: 'Reto del mes: La Galería Responsive', date: '2026-10-31', lugar: 'GitHub Discussions', confirmado: false },
  { title: 'Reto del mes: La Galería Responsive', date: '2026-11-01', lugar: 'GitHub Discussions', confirmado: false },
  { title: 'Directo: Preguntas y respuestas sobre JavaScript', date: '2026-11-15', lugar: 'Twitch', confirmado: false },
  { title: 'Reto del mes: El Validador de Formulario', date: '2026-11-30', lugar: 'GitHub Discussions', confirmado: false },
  { title: 'Directo: Repaso del año y novedades 2027', date: '2026-12-15', lugar: 'Twitch', confirmado: false },
  { title: 'Reto del mes: El Contador de Clics', date: '2026-12-31', lugar: 'GitHub Discussions', confirmado: false },
  { title: 'Lanzamiento del libro', date: '2026-10-18', lugar: 'GitHub Pages', confirmado: false },
  { title: 'Charla: Introducción al desarrollo web', date: '2026-10-15', lugar: 'Meetup Madrid', confirmado: false },
  // Fechas que figuraban en el calendario anterior; pueden ser duplicados.
  { title: 'Taller: Tu primer portfolio', date: '2026-11-15', color: '#a78bfa', confirmado: false },
  { title: 'Directo: Entrevistas técnicas', date: '2026-12-20', color: '#22d3ee', confirmado: false },
  { title: 'Charla: Introducción', date: '2026-10-01', color: '#16a34a', confirmado: false },
  { title: 'Reto Semanal #1', date: '2026-10-18', color: '#f59e0b', confirmado: false },
  { title: 'Reto Semanal #2', date: '2026-10-25', color: '#f59e0b', confirmado: false },
  { title: 'Reto Semanal #3', date: '2026-11-01', color: '#f59e0b', confirmado: false },
  { title: 'Reto Semanal #4', date: '2026-11-08', color: '#f59e0b', confirmado: false },
  { title: 'Reto Semanal #5', date: '2026-11-15', color: '#f59e0b', confirmado: false }
];
