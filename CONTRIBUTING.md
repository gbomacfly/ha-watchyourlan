# Contributing

**English** · [Deutsch](CONTRIBUTING.de.md)

Thank you for helping! Bugs and ideas belong in the [issues](https://github.com/gbomacfly/ha-watchyourlan/issues), security problems do not, see [SECURITY.md](SECURITY.md). Problems of the scanner itself belong to [WatchYourLAN](https://github.com/gbomacfly/WatchYourLAN/issues).

## Rules

- Code, comments, commits and pull requests are in English.
- One fix or feature per pull request.
- Changes that users notice get an entry in [CHANGELOG.md](CHANGELOG.md) and [CHANGELOG.de.md](CHANGELOG.de.md).
- Documents and texts in Home Assistant exist in English and German (`translations/en.json` and `de.json`). If you do not speak German, say so in the pull request.

## Tests

You need [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.14
uv pip install -r requirements-test.txt
uv run --no-project pytest
uv run --no-project ruff check .
uv run --no-project ruff format --check .
```

To try the integration, copy or link `custom_components/watchyourlan` into the configuration of a Home Assistant test installation.

## Releases

The version is in `custom_components/watchyourlan/manifest.json` and both changelogs. A tag such as `v1.0.0` creates the release on GitHub, and the Marketplace of Home Assistant offers it as an update.

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md).
