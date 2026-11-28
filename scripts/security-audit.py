#!/usr/bin/env python3
"""
scripts/security-audit.py — Auditoría de seguridad estática del proyecto.

Revisa el código fuente (docs/, overrides/, hooks/, javascripts/, assets/) buscando
patrones de riesgo habituales en un sitio estático:

  1. Enlaces externos con target="_blank" sin rel="noopener noreferrer".
  2. Asignaciones de innerHTML con contenido dinámico (riesgo de XSS).
  3. Uso de localStorage/sessionStorage (datos manipulables por el usuario).
  4. Scripts/CSS de terceros sin Subresource Integrity (SRI).
  5. Patrones peligrosos: document.write, eval, new Function, postMessage sin filtrar origen.
  6. URLs http:// (contenido mixto) fuera de bloques de ejemplo.
  7. Coherencia con la política de cabeceras (scripts/security-headers.json).

Uso:
    python scripts/security-audit.py              # informe legible + código de salida
    python scripts/security-audit.py --json       # salida máquina-legible (CI)
    python scripts/security-audit.py --strict     # también falla con avisos (warnings)

Códigos de salida:
    0  sin errores (puede haber avisos)
    1  hay al menos un error
    2  error de configuración de la propia auditoría

Diseñado sin dependencias externas: solo biblioteca estándar de Python 3.10+.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Directorios que se analizan (rutas relativas a la raíz del repo).
SCAN_DIRS = ["docs", "overrides", "hooks", "javascripts", "assets"]

# Directorios que nunca se analizan, incluso dentro de los anteriores.
EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "site",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    "img",          # imágenes: no contienen código
    "fonts",
    ".claude",
    ".github",
}

TEXT_SUFFIXES = {".md", ".html", ".js", ".yml", ".yaml", ".json", ".py", ".css", ".txt"}

# Rangos de líneas que se ignoran por ser documentación de ejemplo dentro de
# bloques de código markdown (``` ... ```). Se calculan en tiempo de análisis.
CODE_FENCE_RE = re.compile(r"^\s*(```|~~~)")

# ---------------------------------------------------------------------------
# Modelo de resultados
# ---------------------------------------------------------------------------

SEVERITY_ORDER = {"error": 3, "warning": 2, "info": 1}


@dataclass
class Finding:
    rule: str
    severity: str  # error | warning | info
    file: str
    line: int
    message: str
    hint: str = ""

    @property
    def sort_key(self):
        return (-SEVERITY_ORDER.get(self.severity, 0), self.file, self.line, self.rule)


@dataclass
class AuditReport:
    findings: list[Finding] = field(default_factory=list)
    files_scanned: int = 0

    def add(self, *args, **kwargs):
        self.findings.append(Finding(*args, **kwargs))

    def count(self, severity: str) -> int:
        return sum(1 for f in self.findings if f.severity == severity)

    def to_dict(self) -> dict:
        return {
            "files_scanned": self.files_scanned,
            "summary": {
                "errors": self.count("error"),
                "warnings": self.count("warning"),
                "info": self.count("info"),
            },
            "findings": [asdict(f) for f in sorted(self.findings, key=lambda f: f.sort_key)],
        }


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def iter_files() -> list[Path]:
    """Devuelve los ficheros de texto a analizar, ordenados y sin duplicados."""
    seen: set[Path] = set()
    files: list[Path] = []
    for directory in SCAN_DIRS:
        base = ROOT / directory
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if any(part in EXCLUDE_DIRS for part in path.relative_to(ROOT).parts):
                continue
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            files.append(path)
    return sorted(files)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")


def markdown_code_line_numbers(text: str) -> set[int]:
    """
    Devuelve el conjunto de números de línea (1-based) que están dentro de
    bloques de código markdown (``` fenced). En esos bloques el código es
    material didáctico: no se ejecuta en el sitio y se ignora en las reglas
    de XSS/URLs.
    """
    inside = False
    inside_lines: set[int] = set()
    for index, line in enumerate(text.splitlines(), start=1):
        if CODE_FENCE_RE.match(line):
            inside = not inside
            continue
        if inside:
            inside_lines.add(index)
    return inside_lines


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


# ---------------------------------------------------------------------------
# Reglas
# ---------------------------------------------------------------------------

# 1. target="_blank" sin rel con noopener -----------------------------------
A_TAG_RE = re.compile(r"<a\b[^>]*>", re.IGNORECASE)


def rule_blank_links(path: Path, text: str, report: AuditReport) -> None:
    for match in A_TAG_RE.finditer(text):
        tag = match.group(0)
        if not re.search(r'target\s*=\s*["\']?_blank', tag, re.IGNORECASE):
            continue
        rel_m = re.search(r'rel\s*=\s*["\']([^"\']*)["\']', tag, re.IGNORECASE)
        rel_value = rel_m.group(1).lower() if rel_m else ""
        if "noopener" in rel_value or "noreferrer" in rel_value:
            continue
        line = text.count("\n", 0, match.start()) + 1
        report.add(
            "blank-link",
            "warning",
            rel(path),
            line,
            'Enlace con target="_blank" sin rel="noopener noreferrer" (riesgo de tabnabbing).',
            'Añade rel="noopener noreferrer" al enlace.',
        )


# 2. innerHTML con contenido dinámico ---------------------------------------
# Detecta `el.innerHTML = ...` cuyo valor contiene ${...} o concatenación con +.
INNERHTML_ASSIGN_RE = re.compile(r"\.(?:inner|outer)HTML\s*\+?=\s*(.+)")
TEMPLATE_EXPR_RE = re.compile(r"\$\{[^}]+\}")


def rule_dynamic_innerhtml(path: Path, text: str, report: AuditReport, code_lines: set[int]) -> None:
    for index, line in enumerate(text.splitlines(), start=1):
        if path.suffix.lower() == ".md" and index in code_lines:
            continue
        m = INNERHTML_ASSIGN_RE.search(line)
        if not m:
            continue
        rhs = m.group(1)
        # Solo nos interesa contenido dinámico; las cadenas literales son seguras.
        if not (TEMPLATE_EXPR_RE.search(rhs) or "+" in rhs):
            continue
        # innerHTML += ... con literales de estilo (document.body.innerHTML += '<pre ...>')
        # sigue siendo dinámico si incluye variables; ya lo cubrimos arriba.
        report.add(
            "dynamic-innerhtml",
            "warning",
            rel(path),
            index,
            "Asignación dinámica de innerHTML: si el valor viene de fuera (API, localStorage, URL) hay riesgo de XSS.",
            "Usa textContent para texto, o crea nodos con createElement y asigna textContent.",
        )


# 3. Almacenamiento local ---------------------------------------------------
STORAGE_RE = re.compile(r"\blocalStorage\b|\bsessionStorage\b")


def rule_storage(path: Path, text: str, report: AuditReport, code_lines: set[int]) -> None:
    seen_lines: set[int] = set()
    for index, line in enumerate(text.splitlines(), start=1):
        if path.suffix.lower() == ".md" and index in code_lines:
            continue
        if index in seen_lines:
            continue
        if not STORAGE_RE.search(line):
            continue
        # En .md solo nos interesa si hay código real, no explicaciones sueltas.
        seen_lines.add(index)
        report.add(
            "local-storage",
            "info",
            rel(path),
            index,
            "Uso de localStorage/sessionStorage: los datos son manipulables por el usuario.",
            "Valida y sanea siempre lo leído antes de usarlo o pintarlo en el DOM.",
        )


# 4. Terceros sin SRI -------------------------------------------------------
THIRD_PARTY_RESOURCE_RE = re.compile(
    r"<(script|link)\b[^>]*?(?:src|href)\s*=\s*[\"']?(https?://[^\"'\s>]+)",
    re.IGNORECASE,
)
SRI_RE = re.compile(r"\bintegrity\s*=\s*[\"'][^\"']+[\"']", re.IGNORECASE)
# Recursos que no admiten SRI de forma práctica (documentos, feeds, fuentes CSS
# que ya llevan su propio CORS) o que son referencias documentales.
SRI_EXEMPT_HOSTS = (
    "youtube.com",
    "youtu.be",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "giscus.app",
    "librepay.io",
    "ko-fi.com",
    "buymeacoffee.com",
    "paypal.com",
    "w3.org",
    "schema.org",
    "developer.mozilla.org",
    "caniuse.com",
    "json-schema.org",
)


def rule_third_party_sri(path: Path, text: str, report: AuditReport, code_lines: set[int]) -> None:
    for match in THIRD_PARTY_RESOURCE_RE.finditer(text):
        tag_hint = match.group(1).lower()
        url = match.group(2)
        # Localizar la etiqueta completa para comprobar integrity
        start = text.rfind("<", 0, match.start())
        end = text.find(">", match.end())
        tag = text[start:end + 1] if start != -1 and end != -1 else match.group(0)
        line = text.count("\n", 0, match.start()) + 1
        if path.suffix.lower() == ".md" and line in code_lines:
            continue
        if any(host in url for host in SRI_EXEMPT_HOSTS):
            continue
        if SRI_RE.search(tag):
            continue
        report.add(
            "third-party-sri",
            "warning",
            rel(path),
            line,
            f"Recurso de terceros sin Subresource Integrity: {url}",
            "Añade integrity=\"sha384-...\" y crossorigin=\"anonymous\", o aloja el recurso en el propio sitio.",
        )


# 5. Patrones peligrosos ----------------------------------------------------
# Excepciones documentadas: usos revisados que no suponen riesgo.
# Cada entrada es (ruta relativa, número de línea aproximado) -> motivo.
DANGEROUS_ALLOWLIST = {
    "docs/assets/js/certificado.js": (
        "document.write sobre una ventana about:blank propia, "
        "con los datos del usuario escapados antes de escribir"
    ),
}

DANGEROUS_PATTERNS = [
    (re.compile(r"\bdocument\.write(?:ln)?\s*\("), "document.write puede introducir HTML/JS no confiable.", "Construye nodos con DOM API."),
    (re.compile(r"(?<![\w.])eval\s*\("), "eval() ejecuta cadenas como código.", "Evita eval; usa JSON.parse o funciones explícitas."),
    (re.compile(r"\bnew\s+Function\s*\("), "new Function() equivale a eval.", "Evita new Function."),
    (re.compile(r"\bset(?:Timeout|Interval)\s*\(\s*[\"'`]"), "setTimeout/setInterval con cadena ejecuta código.", "Pasa una función en vez de una cadena."),
]

POSTMESSAGE_RE = re.compile(r"\.postMessage\s*\(")
# Un listener de "message" que comprueba el origen está bien escrito.
POSTMESSAGE_ORIGIN_RE = re.compile(
    r"addEventListener\(\s*[\"']message[\"'][\s\S]{0,400}?\.origin\b"
)


def rule_dangerous(path: Path, text: str, report: AuditReport, code_lines: set[int]) -> None:
    lines = text.splitlines()
    for index, line in enumerate(lines, start=1):
        if path.suffix.lower() == ".md" and index in code_lines:
            continue
        for pattern, message, hint in DANGEROUS_PATTERNS:
            if not pattern.search(line):
                continue
            reason = DANGEROUS_ALLOWLIST.get(rel(path))
            if reason:
                report.add(
                    "dangerous-api-allowlisted",
                    "info",
                    rel(path),
                    index,
                    f"{message} Excepción revisada: {reason}.",
                    "Revisa esta excepción si el código cambia.",
                )
            else:
                report.add("dangerous-api", "warning", rel(path), index, message, hint)
        if POSTMESSAGE_RE.search(line) and not POSTMESSAGE_ORIGIN_RE.search(text):
            report.add(
                "postmessage",
                "info",
                rel(path),
                index,
                "Uso de postMessage; asegúrate de fijar targetOrigin explícito.",
                "Usa postMessage(data, 'https://dominio-exacto') en lugar de '*'.",
            )


# 6. http:// en contenido real ---------------------------------------------
HTTP_URL_RE = re.compile(r"(?<![\w/:])http://([a-z0-9.-]+)", re.IGNORECASE)
# El namespace de SVG/XML se escribe con http:// por definición del estándar:
# no es una petición de red y no supone contenido mixto.
HTTP_ALLOWED_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "www.w3.org", "www.w3.org/2000/svg"}


def rule_mixed_content(path: Path, text: str, report: AuditReport, code_lines: set[int]) -> None:
    for index, line in enumerate(text.splitlines(), start=1):
        if path.suffix.lower() == ".md" and index in code_lines:
            continue
        for m in HTTP_URL_RE.finditer(line):
            host = m.group(1).lower()
            if host in HTTP_ALLOWED_HOSTS:
                continue
            report.add(
                "mixed-content",
                "warning",
                rel(path),
                index,
                f"URL http:// sin cifrar: http://{host}",
                "Usa https:// para evitar contenido mixto y ataques de intermediario.",
            )


# 7. Coherencia con la política de cabeceras -------------------------------
HEADERS_POLICY_FILE = ROOT / "security" / "headers.json"
SITE_DIR = ROOT / "site"


def rule_headers_policy(report: AuditReport) -> None:
    """Comprueba que los scripts inline del sitio compilado estén permitidos por la CSP."""
    if not HEADERS_POLICY_FILE.is_file():
        report.add(
            "csp-policy",
            "warning",
            "security/headers.json",
            0,
            "No existe el fichero de política de cabeceras.",
            "Genera el sitio con mkdocs build (lo escribe hooks/csp_headers.py).",
        )
        return
    if not SITE_DIR.is_dir():
        report.add(
            "csp-policy",
            "info",
            "site/",
            0,
            "Directorio site/ ausente: se omite la comprobación de hashes de la CSP.",
            "Ejecuta 'mkdocs build' antes de la auditoría para verificar la CSP.",
        )
        return

    try:
        policy = json.loads(HEADERS_POLICY_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.add(
            "csp-policy",
            "error",
            "security/headers.json",
            0,
            f"JSON inválido en la política de cabeceras: {exc}",
            "Corrige el JSON generado.",
        )
        return

    csp = policy.get("headers", {}).get("Content-Security-Policy", "")
    if not csp:
        report.add("csp-policy", "error", "security/headers.json", 0, "La política no contiene Content-Security-Policy.")
        return
    script_src = next((part.strip() for part in csp.split(";") if part.strip().startswith("script-src")), "")
    if "'unsafe-inline'" in script_src or "'unsafe-eval'" in script_src:
        report.add(
            "csp-policy",
            "error",
            "security/headers.json",
            0,
            "script-src permite 'unsafe-inline' o 'unsafe-eval', lo que anula la protección frente a XSS.",
            "Usa hashes (sha256-...) de los scripts inline en lugar de relajar script-src.",
        )
    elif "'unsafe-inline'" in csp:
        report.add(
            "csp-policy",
            "info",
            "security/headers.json",
            0,
            "'unsafe-inline' aparece solo en style-src (riesgo aceptado para el tema).",
            "El objetivo a medio plazo es eliminarlo también de los estilos.",
        )
    if "'unsafe-eval'" in csp:
        report.add(
            "csp-policy",
            "error",
            "security/headers.json",
            0,
            "La CSP permite 'unsafe-eval'.",
            "Elimina 'unsafe-eval' de script-src.",
        )


# ---------------------------------------------------------------------------
# Orquestación
# ---------------------------------------------------------------------------


def run_audit() -> AuditReport:
    report = AuditReport()
    files = iter_files()
    report.files_scanned = len(files)

    for path in files:
        text = read_text(path)
        code_lines = markdown_code_line_numbers(text) if path.suffix.lower() == ".md" else set()

        if path.suffix.lower() in {".md", ".html"}:
            rule_blank_links(path, text, report)
            rule_third_party_sri(path, text, report, code_lines)

        if path.suffix.lower() in {".js", ".html", ".md", ".py"}:
            rule_dynamic_innerhtml(path, text, report, code_lines)
            rule_dangerous(path, text, report, code_lines)

        if path.suffix.lower() in {".js", ".html", ".md"}:
            rule_storage(path, text, report, code_lines)

        if path.suffix.lower() in {".md", ".html", ".js", ".yml", ".yaml", ".py"}:
            rule_mixed_content(path, text, report, code_lines)

    rule_headers_policy(report)
    return report


def print_text_report(report: AuditReport) -> None:
    findings = sorted(report.findings, key=lambda f: f.sort_key)
    icons = {"error": "✖", "warning": "▲", "info": "·"}
    if findings:
        print(f"\nAuditoría de seguridad — {report.files_scanned} ficheros analizados\n")
        for f in findings:
            print(f"{icons.get(f.severity, '?')} [{f.severity.upper()}] {f.file}:{f.line}  ({f.rule})")
            print(f"    {f.message}")
            if f.hint:
                print(f"    → {f.hint}")
    else:
        print(f"Sin hallazgos en {report.files_scanned} ficheros.")

    print(
        f"\nResumen: {report.count('error')} errores · "
        f"{report.count('warning')} avisos · {report.count('info')} informativos"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Auditoría de seguridad estática.")
    parser.add_argument("--json", action="store_true", help="Salida JSON")
    parser.add_argument("--strict", action="store_true", help="Los avisos también hacen fallar (exit 1)")
    parser.add_argument("--quiet-info", action="store_true", help="Oculta hallazgos informativos")
    args = parser.parse_args(argv)

    report = run_audit()
    if args.quiet_info:
        report.findings = [f for f in report.findings if f.severity != "info"]

    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print_text_report(report)

    if report.count("error"):
        return 1
    if args.strict and report.count("warning"):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
