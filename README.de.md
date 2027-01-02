<h1><img src="assets/logo.png" width="28" alt=""> WatchYourLAN für Home Assistant</h1>

[English](README.md) · **Deutsch**

[![CI](https://github.com/gbomacfly/ha-watchyourlan/actions/workflows/ci.yml/badge.svg)](https://github.com/gbomacfly/ha-watchyourlan/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/gbomacfly/ha-watchyourlan)](https://github.com/gbomacfly/ha-watchyourlan/releases)
[![Marketplace](https://img.shields.io/badge/Marketplace-%C3%BCber%20Link-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace)
[![Lizenz](https://img.shields.io/badge/Lizenz-MIT-blue.svg)](LICENSE)

Diese Integration bringt die Geräte, die [WatchYourLAN](https://github.com/gbomacfly/WatchYourLAN) in deinem Netzwerk findet, nach Home Assistant: wer zu Hause ist, IP-Adresse und offene Ports jedes Geräts, wie viele Geräte online sind und welches Gerät neu ist.

![Die Integration in Home Assistant](assets/integration-de.png)
![Ein Gerät mit IP-Adresse, offenen Ports und mehr](assets/device-de.png)
![Sensoren, Scan-Knopf und Ereignis](assets/service-de.png)

> [!WARNING]
> **Diese Integration schreibt eine KI** (Claude, Anthropic), und **kein Mensch hat den Code Zeile für Zeile geprüft.**
> Nutzung auf eigene Gefahr, siehe [LICENSE](LICENSE).

## Voraussetzungen

- Home Assistant 2026.10 oder neuer
- Ein laufendes [WatchYourLAN](https://gbomacfly.github.io/WatchYourLAN/de/) aus diesem Fork, das Home Assistant erreichen kann. Getestet ist 2.28.0.

Läuft WatchYourLAN als App (Add-on) in Home Assistant, schalte in der Konfiguration der App **Direkter Zugriff ohne Login** ein und starte sie neu. Sonst weist sie die Integration ab. Danach kann jeder in deinem Netzwerk WatchYourLAN ohne Login öffnen.

## Installation

### Mit dem Marketplace

[![Dieses Repository im Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=gbomacfly&repository=ha-watchyourlan&category=integration)

1. Klicke auf den Knopf. Oder öffne **Einstellungen > Marketplace**, klicke oben rechts auf **Über Link hinzufügen** und gib `https://github.com/gbomacfly/ha-watchyourlan` ein.
2. Installiere **WatchYourLAN** und starte Home Assistant neu.

Für Repositories, die über einen Link hinzugefügt wurden, braucht der Marketplace ein verbundenes GitHub-Konto, und er sucht nur alle 48 Stunden nach Updates. Willst du sofort aktualisieren, öffne im Marketplace die Seite von WatchYourLAN und wähle oben rechts im Drei-Punkte-Menü den Eintrag zum Installieren einer anderen Version.

Der Marketplace gehört seit 2026.11 zu Home Assistant und ersetzt HACS. In Home Assistant 2026.10 öffnest du HACS, wählst oben rechts im Menü **Benutzerdefinierte Repositories** und fügst dieselbe Adresse mit dem Typ **Integration** hinzu.

### Von Hand

Kopiere den Ordner `custom_components/watchyourlan` in den Ordner `custom_components` deiner Home-Assistant-Konfiguration und starte Home Assistant neu.

## Einrichtung

[![Integration hinzufügen](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=watchyourlan)

Klicke auf den Knopf oder öffne **Einstellungen > Geräte & Dienste > Integration hinzufügen** und wähle **WatchYourLAN**.

| Feld | Bedeutung |
| ---- | --------- |
| Adresse | So öffnest du WatchYourLAN im Browser, zum Beispiel `http://192.168.1.10:8840` |
| Zertifikat prüfen | Nur bei `https` wichtig. Schalte es bei einem selbst signierten Zertifikat aus. |
| Geräte als Entitäten | Alle Geräte oder nur die, die du in WatchYourLAN als bekannt markiert hast |

Die Adresse änderst du später mit **Neu konfigurieren**, die Auswahl der Geräte über das Zahnrad.

Schützt ein Login wie Authelia oder ForAuth dein WatchYourLAN, nimm eine Adresse, die daran vorbeiführt. Benutzername und Passwort für Basic Auth können in der Adresse stehen: `https://benutzer:passwort@example.com`.

## Entitäten

| Entität | Inhalt |
| ------- | ------ |
| Geräte-Tracker, einer je Gerät | **Zuhause**, wenn das Gerät beim letzten Scan geantwortet hat, sonst **Abwesend**. Attribute: IP- und MAC-Adresse, Hostname, Hersteller, Interface, bekannt oder nicht, Tags und bei Geräten, die offline sind, wann sie zuletzt gesehen wurden. |
| Sensoren je Gerät | IP-Adresse, Interface und wann es zuletzt gesehen wurde. Nach einem Portscan in WatchYourLAN auch die offenen Ports. |
| **Bekannt**, je Gerät | Ob du das Gerät in WatchYourLAN als bekannt markiert hast |
| Sensoren von WatchYourLAN | Anzahl der Geräte: alle, online, offline, bekannt und unbekannt |
| Ereignis **Neues Gerät** | Löst aus, wenn WatchYourLAN ein Gerät zum ersten Mal findet. Attribute: `name`, `ip`, `mac`, `vendor`, `interface`, `url` |
| Knopf **Jetzt scannen** | Startet sofort einen Scan |

- Home Assistant fragt WatchYourLAN alle 30 Sekunden. Wie schnell ein Gerät auftaucht oder verschwindet, hängt deshalb vor allem vom Scan-Intervall in WatchYourLAN ab.
- Benennst du ein Gerät in WatchYourLAN um, ändert sich auch sein Name in Home Assistant. Löschst du es dort, verschwindet es auch hier.
- Kennt eine andere Integration ein Gerät mit derselben MAC-Adresse, verknüpft Home Assistant beide miteinander.
- **Zuletzt gesehen** ändert sich höchstens alle 15 Minuten, solange ein Gerät online ist. Das hält die Datenbank von Home Assistant klein. WatchYourLAN muss dieselbe Zeitzone haben wie Home Assistant, in Docker stellst du sie mit `TZ` ein.
- Brauchst du eine Entität nicht, deaktiviere sie in ihren Einstellungen.
- Du kannst einen Geräte-Tracker einer Person zuordnen, zum Beispiel den ihres Handys. Schalte am Handy die private (zufällige) WLAN-Adresse für dein Netzwerk aus, sonst taucht es womöglich immer wieder als neues Gerät auf.

## Beispiel: eine Nachricht bei jedem neuen Gerät

Ersetze `notify.mobile_app_handy` durch die Aktion deines Geräts:

```yaml
alias: Neues Gerät im Netzwerk
mode: queued
max: 50
triggers:
  - trigger: state
    entity_id: event.watchyourlan_neues_gerat
    not_from: unavailable
    not_to: unavailable
actions:
  - action: notify.mobile_app_handy
    data:
      title: Neues Gerät im Netzwerk
      message: >-
        {{ trigger.to_state.attributes.name }}
        ({{ trigger.to_state.attributes.ip }},
        {{ trigger.to_state.attributes.vendor }})
```

Die Entitäts-ID hängt von der Sprache von Home Assistant ab. Deine findest du auf der Seite der Integration.

Für Geräte, die WatchYourLAN findet, während Home Assistant nicht läuft, löst das Ereignis nicht aus. Die [Benachrichtigungen von WatchYourLAN](https://gbomacfly.github.io/WatchYourLAN/de/) haben diese Lücke nicht.

## Probleme

- **WatchYourLAN ist nicht erreichbar:** Öffne die Adresse im Browser. In einem Container ist `localhost` der Container selbst, nimm also die IP-Adresse des Servers.
- **Der Zugriff wurde verweigert:** Siehe [Voraussetzungen](#voraussetzungen) bei der App oder [Einrichtung](#einrichtung) bei einem Login.
- **Etwas anderes:** Lade auf der Seite der Integration die Diagnosedaten herunter und öffne ein [Issue](https://github.com/gbomacfly/ha-watchyourlan/issues). Namen, Adressen und Passwörter stehen nicht darin.

## Entfernen

Lösche WatchYourLAN unter **Einstellungen > Geräte & Dienste**, deinstalliere es danach im Marketplace und starte Home Assistant neu.

## Mehr

[Änderungen](CHANGELOG.de.md) · [Mitmachen](CONTRIBUTING.de.md) · [Sicherheit](SECURITY.de.md) · [Barrierefreiheit](ACCESSIBILITY.de.md) · [Verhaltenskodex](CODE_OF_CONDUCT.de.md)

WatchYourLAN stammt von [aceberg](https://github.com/aceberg/WatchYourLAN). Diese Integration ist für den [Fork von gbomacfly](https://github.com/gbomacfly/WatchYourLAN) gemacht und nicht mit dem Original getestet. Lizenz: [MIT](LICENSE)
