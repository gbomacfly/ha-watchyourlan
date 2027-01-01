#!/bin/sh
# Prints the section of a version from CHANGELOG.md, for the release page on GitHub.
# Fails if the version is not the same everywhere.
# Usage: release-notes.sh <version>, for example 1.0.0 or v1.0.0

set -eu

version=${1#v}
cd "$(dirname "$0")/.."

grep -qF "\"version\": \"$version\"" custom_components/watchyourlan/manifest.json || {
  echo "manifest.json has another version than $version" >&2
  exit 1
}
grep -qF "## [$version]" CHANGELOG.de.md || {
  echo "CHANGELOG.de.md has no entry for $version" >&2
  exit 1
}

notes=$(awk -v start="## [$version]" '
  index($0, "## ") == 1 { found = index($0, start) == 1; next }
  found
' CHANGELOG.md)

if [ -z "$notes" ]; then
  echo "CHANGELOG.md has no entry for $version" >&2
  exit 1
fi

cat <<END
$notes

---

[Installation](https://github.com/gbomacfly/ha-watchyourlan#installation) · [All changes](https://github.com/gbomacfly/ha-watchyourlan/blob/main/CHANGELOG.md)
END
