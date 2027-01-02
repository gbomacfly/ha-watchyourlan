# Änderungen

[English](CHANGELOG.md) · **Deutsch**

## [1.1.2] - 2027-01-02

### Behoben

- Namen wie `printer.lan.` enden nicht mehr mit einem Punkt, auch wenn eine ältere Version von WatchYourLAN sie so gespeichert hat.

## [1.1.1] - 2027-01-02

### Geändert

- **Bekannt** zeigt Ja oder Nein statt Ein oder Aus.
- Die Anleitung erklärt, wie du ein Update sofort bekommst, und hat neue Screenshots.
- Die README sagt, dass eine KI die Integration schreibt.

## [1.1.0] - 2027-01-01

### Neu

- Jedes Gerät zeigt seine IP-Adresse, sein Interface, wann es zuletzt gesehen wurde, ob es bekannt ist und nach einem Portscan seine offenen Ports. Bisher standen diese Angaben nur in den Attributen des Geräte-Trackers.

### Geändert

- Namen aus dem DNS enden nicht mehr mit einem Punkt, zum Beispiel `drucker.lan` statt `drucker.lan.`.

## [1.0.1] - 2027-01-01

### Geändert

- Die Anleitung beschreibt die Installation über den Marketplace, der HACS seit Home Assistant 2026.11 ersetzt. An der Integration selbst ändert sich nichts.

## [1.0.0] - 2027-01-01

Erste Version.

### Neu

- Einrichtung in der Oberfläche von Home Assistant, auf Deutsch und Englisch
- Ein Geräte-Tracker für jedes Gerät im Netzwerk, wahlweise für alle oder nur für die bekannten
- Sensoren für die Anzahl der Geräte: alle, online, offline, bekannt und unbekannt
- Ein Ereignis bei jedem neuen Gerät
- Ein Knopf, der einen Scan startet
- Diagnosedaten ohne private Angaben
