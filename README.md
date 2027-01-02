<h1><img src="assets/logo.png" width="28" alt=""> WatchYourLAN for Home Assistant</h1>

**English** · [Deutsch](README.de.md)

[![CI](https://github.com/gbomacfly/ha-watchyourlan/actions/workflows/ci.yml/badge.svg)](https://github.com/gbomacfly/ha-watchyourlan/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/gbomacfly/ha-watchyourlan)](https://github.com/gbomacfly/ha-watchyourlan/releases)
[![Marketplace](https://img.shields.io/badge/Marketplace-add%20from%20link-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

This integration brings the devices that [WatchYourLAN](https://github.com/gbomacfly/WatchYourLAN) finds in your network into Home Assistant: who is at home, the IP address and open ports of each device, how many devices are online, and which device is new.

![The integration in Home Assistant](assets/integration.png)
![A device with its IP address, open ports and more](assets/device.png)
![Sensors, scan button and event](assets/service.png)

> [!WARNING]
> **This integration is written by an AI** (Claude, Anthropic), and **no human has reviewed the code line by line.**
> Use at your own risk, see [LICENSE](LICENSE).

## Requirements

- Home Assistant 2026.10 or newer
- A running [WatchYourLAN](https://gbomacfly.github.io/WatchYourLAN/) of this fork that Home Assistant can reach. It is tested with 2.28.0.

If WatchYourLAN runs as an app (add-on) in Home Assistant, turn on **Direct access without login** in the configuration of the app and restart it. Otherwise it refuses the integration. Everyone in your network can then open WatchYourLAN without a login.

## Installation

### With the Marketplace

[![Open this repository in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=gbomacfly&repository=ha-watchyourlan&category=integration)

1. Click the button. Or open **Settings > Marketplace**, click **Add from link** at the top right and enter `https://github.com/gbomacfly/ha-watchyourlan`.
2. Install **WatchYourLAN** and restart Home Assistant.

For repositories added from a link, the Marketplace needs a connected GitHub account, and it only checks for updates every 48 hours. To update right away, open the page of WatchYourLAN in the Marketplace and choose **Install another version** in the three-dot menu at the top right.

The Marketplace is part of Home Assistant since 2026.11 and replaces HACS. In Home Assistant 2026.10, open HACS, choose **Custom repositories** in the menu at the top right and add the same address with the type **Integration**.

### By hand

Copy the folder `custom_components/watchyourlan` into the folder `custom_components` of your Home Assistant configuration and restart Home Assistant.

## Setup

[![Add the integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=watchyourlan)

Click the button, or open **Settings > Devices & services > Add integration** and choose **WatchYourLAN**.

| Field | Meaning |
| ----- | ------- |
| Address | How you open WatchYourLAN in the browser, for example `http://192.168.1.10:8840` |
| Verify certificate | Only matters for `https`. Turn it off for a self-signed certificate. |
| Devices as entities | All devices, or only those that you marked as known in WatchYourLAN |

You can change the address later with **Reconfigure**, and the choice of devices with the gear icon.

If a login such as Authelia or ForAuth protects WatchYourLAN, use an address that bypasses it. A user name and password for basic authentication can be part of the address: `https://user:password@example.com`.

## Entities

| Entity | Content |
| ------ | ------- |
| Device tracker, one for each device | **Home** if the device answered the last scan, otherwise **Away**. Attributes: IP and MAC address, host name, vendor, interface, known or not, tags, and when it was last seen while it is offline. |
| Sensors for each device | IP address, interface and when it was last seen. After a port scan in WatchYourLAN also the open ports. |
| **Known**, for each device | Whether you marked the device as known in WatchYourLAN |
| Sensors of WatchYourLAN | Number of devices: all, online, offline, known and unknown |
| Event **New device** | Triggers when WatchYourLAN finds a device for the first time. Attributes: `name`, `ip`, `mac`, `vendor`, `interface`, `url` |
| Button **Scan now** | Starts a scan right away |

- Home Assistant asks WatchYourLAN every 30 seconds. How fast a device appears or disappears therefore mostly depends on the scan interval in WatchYourLAN.
- If you rename a device in WatchYourLAN, its name changes in Home Assistant too. If you delete it there, it disappears here as well.
- If another integration knows a device by the same MAC address, Home Assistant links the two.
- **Last seen** changes at most every 15 minutes while a device is online. This keeps the database of Home Assistant small. WatchYourLAN needs the same time zone as Home Assistant, in Docker you set it with `TZ`.
- If you don't need an entity, disable it in its settings.
- You can assign a device tracker to a person, for example the one of their phone. Turn off the private (random) Wi-Fi address of the phone for your network, or it may appear as a new device again and again.

## Example: a message for each new device

Replace `notify.mobile_app_phone` with the action of your device:

```yaml
alias: New device in the network
mode: queued
max: 50
triggers:
  - trigger: state
    entity_id: event.watchyourlan_new_device
    not_from: unavailable
    not_to: unavailable
actions:
  - action: notify.mobile_app_phone
    data:
      title: New device in the network
      message: >-
        {{ trigger.to_state.attributes.name }}
        ({{ trigger.to_state.attributes.ip }},
        {{ trigger.to_state.attributes.vendor }})
```

The entity ID depends on the language of Home Assistant. You find yours on the page of the integration.

The event does not trigger for devices that WatchYourLAN finds while Home Assistant is not running. The [notifications of WatchYourLAN](https://gbomacfly.github.io/WatchYourLAN/) do not have this gap.

## Problems

- **WatchYourLAN cannot be reached:** Open the address in a browser. In a container, `localhost` means the container itself, so use the IP address of the server.
- **Access was refused:** See [Requirements](#requirements) for the app, or [Setup](#setup) for a login.
- **Anything else:** Download the diagnostics on the page of the integration and open an [issue](https://github.com/gbomacfly/ha-watchyourlan/issues). They contain no names, addresses or passwords.

## Removal

Delete WatchYourLAN under **Settings > Devices & services**, then uninstall it in the Marketplace and restart Home Assistant.

## More

[Changes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Accessibility](ACCESSIBILITY.md) · [Code of conduct](CODE_OF_CONDUCT.md)

WatchYourLAN was created by [aceberg](https://github.com/aceberg/WatchYourLAN). This integration is made for the [fork by gbomacfly](https://github.com/gbomacfly/WatchYourLAN) and is not tested with the original. License: [MIT](LICENSE)
