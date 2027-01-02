# Changelog

**English** · [Deutsch](CHANGELOG.de.md)

## [1.1.2] - 2027-01-02

### Fixed

- Names such as `printer.lan.` no longer end with a dot, also when an older version of WatchYourLAN stored them that way.

## [1.1.1] - 2027-01-02

### Changed

- **Known** shows Yes or No instead of On or Off.
- The instructions explain how to get an update right away, and have new screenshots.
- The README says that the integration is written by an AI.

## [1.1.0] - 2027-01-01

### Added

- Each device shows its IP address, its interface, when it was last seen, whether it is known and, after a port scan, its open ports. Before, these were only attributes of the device tracker.

### Changed

- Names from the DNS no longer end with a dot, for example `printer.lan` instead of `printer.lan.`.

## [1.0.1] - 2027-01-01

### Changed

- The instructions describe the installation through the Marketplace, which replaces HACS since Home Assistant 2026.11. The integration itself is unchanged.

## [1.0.0] - 2027-01-01

First version.

### Added

- Setup in the web interface of Home Assistant, in English and German
- A device tracker for each device in the network, for all devices or only the known ones
- Sensors for the number of devices: all, online, offline, known and unknown
- An event for each new device
- A button that starts a scan
- Diagnostics without private data
