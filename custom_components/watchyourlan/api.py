"""Client for the API of WatchYourLAN."""

from __future__ import annotations

import json
from dataclasses import dataclass
from http import HTTPStatus
from typing import Any, Self

import aiohttp
from yarl import URL

TIMEOUT = aiohttp.ClientTimeout(total=15)


class WatchYourLanError(Exception):
    """WatchYourLAN can't be reached or sent an error."""


class WatchYourLanAccessError(WatchYourLanError):
    """Access is refused, for example because the app only allows Home Assistant."""


class WatchYourLanResponseError(WatchYourLanError):
    """Something answers at this address, but it is not WatchYourLAN."""


@dataclass(frozen=True, slots=True, kw_only=True)
class Host:
    """A device that WatchYourLAN has found."""

    id: int
    mac: str
    name: str
    hostname: str
    ip: str
    vendor: str
    interface: str
    last_seen: str
    ports: tuple[int, ...] | None  # open ones, None without a port scan
    tags: tuple[str, ...]
    known: bool
    online: bool

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> Self:
        """Create a host from an entry of /api/all."""
        vendor = data.get("Hw") or ""
        if vendor.startswith("(Unknown"):  # a random or virtual address
            vendor = ""
        scan = data.get("PortScan") or {}
        return cls(
            id=int(data["ID"]),
            mac=str(data["Mac"]).lower(),
            # Older versions of WatchYourLAN stored names from the DNS as "printer.lan."
            name=(data.get("Name") or "").rstrip("."),
            hostname=(data.get("DNS") or "").rstrip("."),
            ip=data.get("IP") or "",
            vendor=vendor,
            interface=data.get("Iface") or "",
            last_seen=data.get("Date") or "",
            ports=tuple(sorted(int(entry["Port"]) for entry in scan.get("Ports") or ()))
            if scan.get("ScannedAt")
            else None,
            tags=tuple(data.get("Tags") or ()),
            known=bool(data.get("Known")),
            online=bool(data.get("Now")),
        )

    @property
    def label(self) -> str:
        """Return the best available name."""
        return self.name or self.hostname or self.ip or self.mac


def normalize_url(text: str) -> str:
    """Return the base address, or raise ValueError if it can't be one."""
    text = text.strip()
    if "://" not in text:
        text = f"http://{text}"
    url = URL(text)
    if url.scheme not in ("http", "https") or not url.host:
        raise ValueError("not a web address")
    return str(url.with_query(None).with_fragment(None)).rstrip("/")


class WatchYourLanClient:
    """Client for the API of WatchYourLAN."""

    def __init__(self, session: aiohttp.ClientSession, url: str) -> None:
        """Initialize the client with the address of the web GUI."""
        self._session = session
        self._url = url

    async def _get(self, path: str) -> Any:
        try:
            async with self._session.get(
                f"{self._url}/api/{path}", timeout=TIMEOUT
            ) as response:
                if response.status in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN):
                    raise WatchYourLanAccessError(f"access refused ({response.status})")
                if response.status >= HTTPStatus.INTERNAL_SERVER_ERROR:
                    raise WatchYourLanError(f"server error ({response.status})")
                if response.status != HTTPStatus.OK:
                    raise WatchYourLanResponseError(
                        f"unexpected answer ({response.status})"
                    )
                return json.loads(await response.text())
        except (TimeoutError, aiohttp.ClientError) as err:
            raise WatchYourLanError(str(err) or type(err).__name__) from err
        except ValueError as err:
            raise WatchYourLanResponseError("the answer is not JSON") from err

    async def version(self) -> str:
        """Return the version of WatchYourLAN."""
        version = await self._get("version")
        if not isinstance(version, str):
            raise WatchYourLanResponseError("the answer is not a version")
        return version

    async def hosts(self) -> list[Host]:
        """Return all devices."""
        data = await self._get("all")
        try:
            return [Host.from_json(entry) for entry in data or []]
        except (KeyError, TypeError, ValueError, AttributeError) as err:
            raise WatchYourLanResponseError("the answer is not a device list") from err

    async def scan(self) -> None:
        """Start a scan now."""
        await self._get("rescan")
