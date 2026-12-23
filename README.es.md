<p align="center">
  <img src="assets/banner.svg" alt="repo-xray banner" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> | <b>Español</b>
</p>

---

**Radiografía instantánea de cualquier repositorio en menos de 1 segundo: mapa compacto `REPO_MAP.md` + diagrama Mermaid para ahorrar tokens en Codex / Claude Code / Cursor, escáner de secretos y reporte HTML visual offline. Cero dependencias, cero API keys.**

## Instalación rápida

```bash
pip install git+https://github.com/wiss02/repo-xray.git
```

O ejecutar directo sin instalar:

```bash
git clone https://github.com/wiss02/repo-xray.git
cd repo-xray
PYTHONPATH=src python3 -m repo_xray scan /ruta/a/tu-repo
```

## Comandos principales

- **`repo-xray scan . --fail-on-secrets`**: Resumen completo de lenguajes, puntaje de salud (0–100), archivos más grandes y detección de claves API expuestas (ideal para CI).
- **`repo-xray map . -o REPO_MAP.md`**: Genera un mapa arquitectónico con diagrama **Mermaid** y extracción de clases/funciones (AST en Python + Kotlin, Java, TS/JS, Go y Rust) para darle contexto limpio a **Codex, Claude Code, Cursor o Gemini CLI**.
- **`repo-xray report . -o reporte.html`**: Crea un dashboard HTML interactivo modo oscuro 100% offline.

## Licencia

Distribuido bajo licencia [MIT](LICENSE).

## Alcance y seguridad

El análisis es heurístico, solo lee archivos UTF-8 regulares y no sigue enlaces simbólicos. Los archivos omitidos se contabilizan; usa `scan . --fail-on-secrets --fail-on-incomplete` para una puerta CI más estricta. Revisa los informes antes de compartirlos; la puntuación no certifica seguridad ni calidad.
