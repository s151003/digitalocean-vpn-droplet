from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


VPN_TAG = "vpn-server"


@dataclass(frozen=True)
class Option:
    slug: str
    name: str


@dataclass(frozen=True)
class SshKeyOption:
    id: int | str
    name: str


@dataclass(frozen=True)
class DropletInfo:
    id: int
    name: str
    status: str
    ip_address: str | None


class DigitalOceanClient:
    def __init__(self, token: str):
        import digitalocean

        self.token = token
        self._digitalocean = digitalocean
        self.manager = digitalocean.Manager(token=token)

    def list_regions(self) -> list[Option]:
        regions = self.manager.get_all_regions()
        options = []
        for region in regions:
            available = getattr(region, "available", True)
            if available:
                options.append(Option(slug=region.slug, name=getattr(region, "name", region.slug)))
        return sorted(options, key=lambda item: item.slug)

    def list_sizes(self) -> list[Option]:
        sizes = self.manager.get_all_sizes()
        options = []
        for size in sizes:
            slug = getattr(size, "slug", "")
            if slug:
                label = f"{slug} ({getattr(size, 'memory', '?')} MB)"
                options.append(Option(slug=slug, name=label))
        return sorted(options, key=lambda item: item.slug)

    def list_ssh_keys(self) -> list[SshKeyOption]:
        keys = self.manager.get_all_sshkeys()
        return [
            SshKeyOption(id=getattr(key, "id", getattr(key, "fingerprint")), name=key.name)
            for key in keys
        ]

    def create_vpn_droplet(
        self,
        *,
        name: str,
        region: str,
        size_slug: str,
        ssh_key_ids: Iterable[int | str],
        user_data: str,
        image: str = "ubuntu-24-04-x64",
    ) -> DropletInfo:
        droplet = self._digitalocean.Droplet(
            token=self.token,
            name=name,
            region=region,
            image=image,
            size_slug=size_slug,
            ssh_keys=list(ssh_key_ids),
            backups=False,
            tags=[VPN_TAG],
            user_data=user_data,
        )
        droplet.create()
        return self.get_droplet(droplet.id)

    def get_droplet(self, droplet_id: int) -> DropletInfo:
        droplet = self.manager.get_droplet(droplet_id)
        return DropletInfo(
            id=droplet.id,
            name=droplet.name,
            status=getattr(droplet, "status", "unknown"),
            ip_address=getattr(droplet, "ip_address", None),
        )
