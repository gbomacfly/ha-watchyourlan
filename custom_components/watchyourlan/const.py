"""Constants for the WatchYourLAN integration."""

import logging
from datetime import timedelta

DOMAIN = "watchyourlan"
LOGGER = logging.getLogger(__package__)

# WatchYourLAN itself scans every two minutes by default, and at most once a minute
SCAN_INTERVAL = timedelta(seconds=30)

CONF_DEVICES = "devices"
DEVICES_ALL = "all"
DEVICES_KNOWN = "known"
