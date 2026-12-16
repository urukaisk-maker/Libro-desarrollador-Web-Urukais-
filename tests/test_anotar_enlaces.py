"""El informe de enlaces debe seguir dejando pistas cuando Lychee falle."""
import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("anotar_enlaces", RAIZ / "scripts" / "anotar_enlaces.py")
modulo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo)


class AnotarEnlacesTest(unittest.TestCase):
    def test_extrae_errores_y_timeouts_no_los_exitos(self):
        texto = """## Summary
OK: 2
### Errors in docs/videos.md
* [ ] [https://ejemplo.test/roto](https://ejemplo.test/roto): 404
### Timeouts in docs/index.md
- [https://ejemplo.test/lento](https://ejemplo.test/lento): timeout
## Completed
* [https://ejemplo.test/bien](https://ejemplo.test/bien)
"""
        lineas = modulo.lineas_diagnostico(texto)
        self.assertEqual(len(lineas), 2)
        self.assertIn("/roto", lineas[0])
        self.assertIn("/lento", lineas[1])
        self.assertNotIn("/bien", "".join(lineas))

    def test_formato_desconocido_conserva_contexto(self):
        self.assertEqual(modulo.lineas_diagnostico("Encabezado\n\nFallo desconocido\n"),
                         ["Encabezado", "Fallo desconocido"])

    def test_escapa_caracteres_de_comandos_de_github(self):
        self.assertEqual(modulo.escapar_comando("100%\r\n::warning::texto"),
                         "100%25%0D%0A::warning::texto")

    def test_informe_ausente_avisa_sin_tapar_fallo_original(self):
        with tempfile.TemporaryDirectory() as carpeta:
            salida = io.StringIO()
            with patch("sys.argv", ["script", str(Path(carpeta) / "inexistente")]), redirect_stdout(salida):
                self.assertEqual(modulo.main(), 0)
            self.assertIn("::warning title=Informe Lychee::", salida.getvalue())

    def test_emite_anotaciones_validas_y_acotadas(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "out.md"
            ruta.write_text("### Errors in docs/index.md\n" + "".join(
                f"* [ ] https://ejemplo.test/{i}?q=50%\n" for i in range(50)
            ), encoding="utf-8")
            salida = io.StringIO()
            with patch("sys.argv", ["script", str(ruta)]), redirect_stdout(salida):
                self.assertEqual(modulo.main(), 0)
            lineas = salida.getvalue().splitlines()
            self.assertEqual(len(lineas), 30)
            self.assertTrue(all(linea.startswith("::error title=Informe Lychee::") for linea in lineas))
            self.assertIn("50%25", lineas[0])


if __name__ == "__main__":
    unittest.main()
