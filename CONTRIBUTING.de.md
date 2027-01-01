# Mitmachen

[English](CONTRIBUTING.md) · **Deutsch**

Danke für deine Hilfe! Fehler und Ideen gehören in die [Issues](https://github.com/gbomacfly/ha-watchyourlan/issues), Sicherheitsprobleme nicht, siehe [SECURITY.de.md](SECURITY.de.md). Probleme des Scanners selbst gehören zu [WatchYourLAN](https://github.com/gbomacfly/WatchYourLAN/issues).

## Regeln

- Code, Kommentare, Commits und Pull Requests sind auf Englisch.
- Eine Korrektur oder Funktion je Pull Request.
- Was Nutzer bemerken, kommt in [CHANGELOG.md](CHANGELOG.md) und [CHANGELOG.de.md](CHANGELOG.de.md).
- Dokumente und Texte in Home Assistant gibt es auf Deutsch und Englisch (`translations/de.json` und `en.json`).

## Tests

Du brauchst [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.14
uv pip install -r requirements-test.txt
uv run --no-project pytest
uv run --no-project ruff check .
uv run --no-project ruff format --check .
```

Zum Ausprobieren kopierst oder verlinkst du `custom_components/watchyourlan` in die Konfiguration einer Testinstallation von Home Assistant.

## Versionen

Die Version steht in `custom_components/watchyourlan/manifest.json` und in beiden Changelogs. Ein Tag wie `v1.0.0` erzeugt das Release auf GitHub, und der Marketplace von Home Assistant bietet es als Update an.

Für dieses Projekt gilt der [Contributor Covenant](CODE_OF_CONDUCT.de.md).
