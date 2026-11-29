"""Tests del orquestador de agentes.

No comprueban que el libro esté perfecto (hay avisos pendientes a propósito),
sino que el sistema de auditoría funcione: que los agentes arranquen, que solo
`qa` pueda bloquear y que el código de salida refleje el informe.
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ORQUESTADOR = RAIZ / "scripts" / "orquestador.py"


class OrquestadorTests(unittest.TestCase):
    def _ejecutar(self, *argumentos: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(ORQUESTADOR), *argumentos],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            timeout=180,
        )

    def test_los_cinco_agentes_existen(self):
        sys.path.insert(0, str(RAIZ / "scripts"))
        import orquestador

        self.assertEqual(
            set(orquestador.AGENTES),
            {"qa", "seo", "seguridad", "practica", "analista"},
        )

    def test_solo_qa_puede_bloquear(self):
        sys.path.insert(0, str(RAIZ / "scripts"))
        import orquestador

        # Si algún día otro agente bloquea, este test avisa: bloquear con normas
        # que el libro aún no cumple hace imposible fusionar nada.
        self.assertEqual(orquestador.BLOQUEANTES, {"qa"})

    def test_json_es_valido(self):
        proceso = self._ejecutar("--json", "seo", "seguridad")
        self.assertEqual(proceso.returncode, 0, proceso.stderr)
        datos = json.loads(proceso.stdout)
        self.assertEqual(len(datos["informes"]), 2)
        self.assertIn("agente", datos["informes"][0])

    def test_ninguna_pagina_es_huerfana(self):
        """Una página sin enlaces entrantes solo se alcanza por el menú.

        Pasó de verdad: `retos/reto-*.md` y `proyectos/proyecto-*.md` estaban
        enlazadas con `<a href="../ruta/">` y el analista, que solo miraba
        enlaces `.md`, las daba por huérfanas. El falso positivo hacía
        invisible un arreglo real: nadie llegaba a los proyectos.
        """
        proceso = self._ejecutar("--json", "analista")
        self.assertEqual(proceso.returncode, 0, proceso.stderr)
        informe = json.loads(proceso.stdout)["informes"][0]
        todos = informe["errores"] + informe["avisos"] + informe["informacion"]
        huerfanas = [h["fichero"] for h in todos if h["regla"] == "estructura/huerfana"]
        self.assertEqual(huerfanas, [], "Páginas sin enlaces entrantes: " + ", ".join(huerfanas))

    def test_la_fecha_de_revision_sale_del_plugin(self):
        """La fecha no se escribe a mano: la pone el plugin desde git.

        La versión anterior de esta regla pedía un `## Última revisión` en
        cada capítulo, que es pedir 38 fechas falsas en dos meses. Ahora se
        comprueba que el plugin esté configurado y que el historial baste.
        """
        config = (RAIZ / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertIn("git-revision-date-localized", config)
        self.assertIn("fetch-depth: 0", (RAIZ / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8"))


    def test_un_agente_inventado_no_revienta(self):
        proceso = self._ejecutar("inexistente")
        self.assertNotEqual(proceso.returncode, 0)
        self.assertIn("agente desconocido", proceso.stderr)


if __name__ == "__main__":
    unittest.main()
