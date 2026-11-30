"""Calidad de los quizzes: lo que se puede medir sin opinar.

Los quizzes se daban por revisados porque «hay 113», que no es una revisión: es
un recuento. Estos tests no juzgan si una pregunta es interesante —eso es
criterio editorial— sino si está bien construida, que sí es objetivo:

1. Toda pregunta tiene **una** respuesta marcada, y está entre sus opciones.
2. Ninguna pregunta tiene una sola opción (esa «pregunta» es una afirmación).
3. No hay opciones que digan lo mismo con otras palabras, ni letras repetidas.
4. No hay opciones perezosas («Todas las anteriores», «Ninguna de las
   anteriores»): el lector las aprende como atajo y acierta sin leer.
5. La respuesta correcta **no se delata por tamaño**. Si casi triplica a la
   media de las demás, se acierta midiendo en vez de sabiendo. Hay un límite
   generoso a propósito: a veces la respuesta correcta necesita matizar y las
   distractoras son cortas porque son falsas y ya está.

El test 5 es el único con umbral, y es el único que puede dar falsos positivos
razonables. Está calibrado para no reñir por matices: en el primer pase marcó
11 de 113, que es una lista corta como para mirarla a mano de vez en cuando.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CAPITULOS = RAIZ / "docs" / "capitulos"

OPCION = re.compile(
    r'<button class="quiz-option"[^>]*data-opt="([a-e])"([^>]*)>(.*?)</button>', re.S
)
PREGUNTA = re.compile(r'<div class="quiz-question">(.*?)</div>', re.S)

#: «Todas», «ninguna», «ambas»… El atajo clásico. En una pregunta de 3 opciones
#: donde la correcta es «Todas las anteriores», no hace falta saber nada.
PEREZOSAS = re.compile(
    r"^\s*(todas|ninguna|ambas|las dos|todas las anteriores|ninguna de las anteriores)\b",
    re.I,
)

#: A partir de este múltiplo sobre la media de las otras, se avisa.
MAXIMO_DESPROPORCION = 2.5
#: Y sólo si además la correcta es larga de verdad.
MINIMO_CARACTERES = 25


def preguntas():
    """Devuelve (capítulo, enunciado, [opciones], letra_correcta) por pregunta."""
    for ruta in sorted(CAPITULOS.glob("*.md")):
        texto = ruta.read_text(encoding="utf-8")
        for bloque in PREGUNTA.findall(texto):
            enunciado = re.search(
                r"<p><strong>\d+\.</strong>\s*(.*?)</p>", bloque, re.S
            )
            opciones = OPCION.findall(bloque)
            correcta = [letra for letra, attrs, _ in opciones if "data-correct" in attrs]
            yield (
                ruta.stem,
                re.sub(r"\s+", " ", enunciado.group(1)).strip() if enunciado else "",
                [(letra, re.sub(r"<[^>]+>", "", texto_opcion).strip())
                 for letra, _, texto_opcion in opciones],
                correcta,
            )


class CadaPreguntaTieneSentido(unittest.TestCase):
    def test_hay_preguntas(self):
        self.assertGreaterEqual(len(list(preguntas())), 100, "se han perdido preguntas")

    def test_una_sola_respuesta_marcada(self):
        malas = [
            f"{cap}: «{enun[:60]}» → {correcta}"
            for cap, enun, _, correcta in preguntas()
            if len(correcta) != 1
        ]
        self.assertEqual(malas, [], "preguntas con 0 o 2 respuestas correctas")

    def test_al_menos_dos_opciones(self):
        malas = [
            f"{cap}: «{enun[:60]}»"
            for cap, enun, opciones, _ in preguntas()
            if len(opciones) < 2
        ]
        self.assertEqual(malas, [], "una pregunta con una opción es una afirmación")

    def test_sin_letras_repetidas(self):
        malas = [
            f"{cap}: «{enun[:60]}»"
            for cap, enun, opciones, _ in preguntas()
            if len({letra for letra, _ in opciones}) != len(opciones)
        ]
        self.assertEqual(malas, [])

    def test_sin_opciones_que_digan_lo_mismo(self):
        malas = []
        for cap, enun, opciones, _ in preguntas():
            textos = [t.lower().rstrip(".") for _, t in opciones]
            if len(set(textos)) != len(textos):
                malas.append(f"{cap}: «{enun[:60]}»")
        self.assertEqual(malas, [], "dos opciones con el mismo texto: una sobra")

    def test_sin_opciones_perezosas(self):
        malas = []
        for cap, enun, opciones, _ in preguntas():
            for _, texto_opcion in opciones:
                limpio = re.sub(r"^[A-E]\)\s*", "", texto_opcion)
                if PEREZOSAS.match(limpio):
                    malas.append(f"{cap}: «{enun[:55]}» → «{limpio[:30]}»")
        self.assertEqual(malas, [], "«Todas/Ninguna de las anteriores» regala la respuesta")

    def test_la_correcta_no_se_delata_por_tamano(self):
        """El fallo medido, no el supuesto: se avisa sólo de casos claros.

        Este test documenta una lista en vez de vigilar un invariante duro,
        porque aquí no lo hay: la respuesta buena puede necesitar una frase y
        las falsas ser un sintagma. El límite es ancho (2,5x) para que no
        convierta esto en una carrera de reescribir preguntas correctas.
        """
        sospechosas = []
        for cap, enun, opciones, correcta in preguntas():
            if len(correcta) != 1:
                continue
            letra = correcta[0]
            textos = dict(opciones)
            if letra not in textos:
                continue
            largo_correcta = len(textos[letra])
            otros = [len(t) for l, t in opciones if l != letra]
            if not otros:
                continue
            media = sum(otros) / len(otros)
            if (
                largo_correcta >= MINIMO_CARACTERES
                and media > 0
                and largo_correcta > MAXIMO_DESPROPORCION * media
            ):
                sospechosas.append(
                    f"{cap}: «{enun[:52]}» ({largo_correcta} vs {media:.0f})"
                )
        self.assertEqual(
            sospechosas,
            [],
            "la respuesta más larga suele ser la correcta: reescribe las opciones "
            "para que midan parecido. Casos: " + " | ".join(sospechosas),
        )


class NoEstanTodasEnLaMismaLetra(unittest.TestCase):
    def test_la_correcta_no_cae_siempre_en_la_misma_letra(self):
        """Si la respuesta fuese siempre la «b», el quiz se aprueba sin leerlo."""
        from collections import Counter

        letras = Counter(
            correcta[0] for _, _, _, correcta in preguntas() if len(correcta) == 1
        )
        total = sum(letras.values())
        self.assertGreater(len(letras), 1)
        for letra, veces in letras.items():
            self.assertLess(
                veces / total,
                0.6,
                f"la letra «{letra}» es la correcta en {veces}/{total} preguntas",
            )


if __name__ == "__main__":
    unittest.main()
