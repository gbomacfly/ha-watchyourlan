# Security Policy

**English** · [Deutsch](SECURITY.de.md)

## Supported versions

Only the [latest release](https://github.com/gbomacfly/ha-watchyourlan/releases/latest) gets security fixes. Please update before you report a problem, if possible.

## Reporting a vulnerability

Please **do not** open a public issue. Open the **Security** tab on [GitHub](https://github.com/gbomacfly/ha-watchyourlan/security) and click **Report a vulnerability**. Only the maintainers can see the report until the problem is fixed.

Please include the version, the steps to reproduce it and the possible impact. You should get a first answer within a few days.

Problems in WatchYourLAN itself belong in the [security policy of WatchYourLAN](https://github.com/gbomacfly/WatchYourLAN/blob/main/SECURITY.md).

## Good to know

- The integration only talks to the address that you enter. Nothing is sent to the internet.
- Home Assistant stores the address unencrypted in its configuration, including a user name and password if the address contains them.
- WatchYourLAN has no login of its own. This is intended and not a vulnerability.
