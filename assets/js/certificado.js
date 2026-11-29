(function () {
  const KEY_CAPITULOS = 'urukais_cap_completados';
  const TOTAL_CAPITULOS = 38;

  function leerCompletados() {
    try {
      const data = JSON.parse(localStorage.getItem(KEY_CAPITULOS));
      return Array.isArray(data) ? data : [];
    } catch {
      return [];
    }
  }

  function formatearFecha(iso) {
    if (!iso) return 'Octubre 2026';
    const [y, m, d] = iso.split('-').map(Number);
    if (!y || !m || !d) return iso;
    const meses = [
      'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
      'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
    ];
    return `${d} de ${meses[m - 1]} de ${y}`;
  }

  function abrirPdfCertificado(nombre, fechaTexto) {
    const win = window.open('', '_blank', 'width=1100,height=780');
    if (!win) {
      window.print();
      return;
    }
    const safeNombre = String(nombre).replace(/[<>&"]/g, (c) => ({
      '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;'
    }[c]));
    const safeFecha = String(fechaTexto).replace(/[<>&"]/g, '');

    win.document.write(`<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Certificado — ${safeNombre}</title>
  <style>
    @page { size: A4 landscape; margin: 12mm; }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
      background: #f4f4fa;
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      color: #1f2328;
    }
    .sheet {
      width: 273mm;
      height: 186mm;
      background: #ffffff;
      padding: 12mm;
      border-radius: 10px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.12);
    }
    .border {
      height: 100%;
      border: 5px double #6a5acd;
      border-radius: 6px;
      padding: 18mm 20mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      text-align: center;
    }
    .logo { font-size: 46px; }
    h1 { margin: 8px 0 4px; font-size: 34px; color: #6a5acd; }
    .sub { margin: 0; font-size: 16px; color: #555; font-weight: 600; }
    .label { margin: 22px 0 6px; font-size: 15px; color: #555; }
    .name {
      font-size: 36px;
      font-weight: 800;
      margin: 6px auto 12px;
      padding: 0 24px 8px;
      border-bottom: 3px solid #00bcd4;
      display: inline-block;
    }
    .desc { max-width: 620px; margin: 0 auto; font-size: 16px; line-height: 1.5; }
    .footer {
      display: flex;
      justify-content: space-around;
      margin-top: 24px;
      font-size: 15px;
    }
    .footer small {
      display: block;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #777;
      margin-bottom: 4px;
    }
    .nota {
      max-width: 560px;
      margin: 14px auto 0;
      font-size: 11px;
      line-height: 1.4;
      color: #8a8a99;
    }
    @media print {
      body { background: #fff; }
      .sheet { box-shadow: none; width: 100%; height: 100%; padding: 0; }
    }
  </style>
</head>
<body>
  <div class="sheet">
    <div class="border">
      <div>
        <div class="logo">📘</div>
        <h1>Certificado de Finalización</h1>
        <p class="sub">Libro del Desarrollador Web — Urukais</p>
      </div>
      <div>
        <p class="label">Se otorga el presente certificado a</p>
        <div class="name">${safeNombre}</div>
        <p class="desc">por haber completado los 38 capítulos del libro, demostrando constancia y dedicación en el aprendizaje del desarrollo web.</p>
        <p class="nota">Este certificado lo genera el propio lector en su navegador: es un reconocimiento simbólico y no un título oficial.</p>
      </div>
      <div class="footer">
        <div><small>Fecha</small><strong>${safeFecha}</strong></div>
        <div><small>Autor</small><strong>Urukais Klick</strong></div>
      </div>
    </div>
  </div>
  <script>window.onload = function () { setTimeout(function () { window.print(); }, 250); };<\/script>
</body>
</html>`);
    win.document.close();
  }

  /** 'Manuel Casimiro Carrasco' -> 'manuel-casimiro-carrasco' */
  function slugNombre(nombre) {
    return String(nombre || 'certificado')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')   // quitar tildes
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '') || 'certificado';
  }

  // Parámetros del enlace autocomprobable (?nombre=&fecha=).
  function leerParametros() {
    try {
      const p = new URLSearchParams(window.location.search);
      return { nombre: (p.get('nombre') || '').trim(), fecha: (p.get('fecha') || '').trim() };
    } catch (e) {
      return { nombre: '', fecha: '' };
    }
  }

  function initCertificado() {
    const form = document.getElementById('certificado-form');
    if (!form || form.dataset.urukaisInit === '1') return;
    form.dataset.urukaisInit = '1';

    const fill = document.getElementById('certificado-progreso-fill');
    const progText = document.getElementById('certificado-progreso-text');
    const inputNombre = document.getElementById('certificado-nombre');
    const inputFecha = document.getElementById('certificado-fecha');
    const prevNombre = document.getElementById('certificado-preview-nombre');
    const prevFecha = document.getElementById('certificado-preview-fecha');
    const btnGenerar = document.getElementById('certificado-generar');
    const btnDescargar = document.getElementById('certificado-descargar');

    const desdeUrl = leerParametros();
    if (inputNombre && desdeUrl.nombre && !inputNombre.value) {
      inputNombre.value = desdeUrl.nombre;
    }
    if (inputFecha && desdeUrl.fecha && !inputFecha.value) {
      inputFecha.value = desdeUrl.fecha;
    }
    if (inputFecha && !inputFecha.value) {
      inputFecha.value = new Date().toISOString().slice(0, 10);
    }

    const completados = leerCompletados().length;
    const pct = Math.min(100, Math.round((completados / TOTAL_CAPITULOS) * 100));
    const desbloqueado = completados >= TOTAL_CAPITULOS;

    if (fill) fill.style.width = `${pct}%`;
    if (progText) {
      progText.textContent = desbloqueado
        ? `¡Enhorabuena! Has completado los ${TOTAL_CAPITULOS}/${TOTAL_CAPITULOS} capítulos (100%). Ya puedes generar tu PDF.`
        : `Progreso actual: ${completados} / ${TOTAL_CAPITULOS} capítulos completados (${pct}%). Completa los 38 para desbloquear la descarga.`;
    }

    if (btnGenerar) btnGenerar.disabled = !desbloqueado;
    if (btnDescargar) btnDescargar.disabled = true;

    const actualizarPreview = () => {
      if (prevNombre && inputNombre) {
        prevNombre.textContent = inputNombre.value.trim() || 'Tu Nombre Aquí';
      }
      if (prevFecha && inputFecha) {
        prevFecha.textContent = formatearFecha(inputFecha.value);
      }
    };

    inputNombre?.addEventListener('input', actualizarPreview);
    inputFecha?.addEventListener('change', actualizarPreview);
    actualizarPreview();

    btnGenerar?.addEventListener('click', () => {
      if (!desbloqueado) return;
      if (!inputNombre?.value.trim()) {
        inputNombre?.focus();
        inputNombre?.reportValidity?.();
        return;
      }
      actualizarPreview();
      if (btnDescargar) btnDescargar.disabled = false;
    });

    btnDescargar?.addEventListener('click', () => {
      if (btnDescargar.disabled) return;
      const nombre = inputNombre?.value.trim() || 'Estudiante';
      const fechaTexto = formatearFecha(inputFecha?.value);
      abrirPdfCertificado(nombre, fechaTexto);
    });
  }

  if (typeof document$ !== 'undefined') {
    document$.subscribe(initCertificado);
  } else if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initCertificado);
  } else {
    initCertificado();
  }
})();
