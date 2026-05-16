from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Protocol

from digitalocean_client import DigitalOceanClient, DropletInfo
from vpn_setup import OPENVPN_PORT, OPENVPN_PROTOCOL, REMOTE_DONE_PATH, REMOTE_PROFILE_PATH, render_openvpn_cloud_init


ProgressCallback = Callable[[str], None]


@dataclass(frozen=True)
class ProvisionRequest:
    api_token: str
    region_slug: str
    size_slug: str
    ssh_key_id: int | str
    ssh_private_key_path: str
    droplet_name: str
    output_dir: Path


@dataclass(frozen=True)
class VpnProfile:
    server_ip: str
    remote_path: str
    local_path: Path
    protocol: str = OPENVPN_PROTOCOL
    port: int = OPENVPN_PORT


class CloudClient(Protocol):
    def create_vpn_droplet(
        self,
        *,
        name: str,
        region: str,
        size_slug: str,
        ssh_key_ids: list[int | str],
        user_data: str,
    ) -> DropletInfo:
        ...

    def get_droplet(self, droplet_id: int) -> DropletInfo:
        ...


class SshSession(Protocol):
    def wait_for_connectivity(self) -> None:
        ...

    def wait_for_path(self, remote_path: str) -> None:
        ...

    def download_file(self, remote_path: str, local_path: str | Path) -> Path:
        ...

    def close(self) -> None:
        ...


class SshFactory(Protocol):
    def __call__(self, hostname: str, user_name: str, private_key: str) -> SshSession:
        ...


def default_ssh_factory(hostname: str, user_name: str, private_key: str) -> SshSession:
    from ssh import SSH

    return SSH(hostname, user_name, private_key)


def wait_for_public_ip(
    cloud: CloudClient,
    droplet_id: int,
    *,
    timeout_seconds: int = 600,
    interval_seconds: int = 10,
    progress: ProgressCallback | None = None,
) -> DropletInfo:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        droplet = cloud.get_droplet(droplet_id)
        if progress:
            progress(f"Droplet status: {droplet.status}")
        if droplet.ip_address:
            return droplet
        time.sleep(interval_seconds)
    raise TimeoutError("Timed out waiting for Droplet public IPv4 address")


def provision_vpn(
    request: ProvisionRequest,
    *,
    cloud: CloudClient | None = None,
    ssh_factory: SshFactory = default_ssh_factory,
    progress: ProgressCallback | None = None,
) -> VpnProfile:
    emit = progress or (lambda message: None)
    cloud_client = cloud or DigitalOceanClient(request.api_token)
    user_data = render_openvpn_cloud_init()

    emit("Creating Droplet")
    droplet = cloud_client.create_vpn_droplet(
        name=request.droplet_name,
        region=request.region_slug,
        size_slug=request.size_slug,
        ssh_key_ids=[request.ssh_key_id],
        user_data=user_data,
    )

    emit("Waiting for public IPv4 address")
    droplet = wait_for_public_ip(cloud_client, droplet.id, progress=emit)
    if not droplet.ip_address:
        raise RuntimeError("Droplet has no public IPv4 address")

    emit(f"Waiting for SSH at {droplet.ip_address}")
    ssh = ssh_factory(droplet.ip_address, "root", request.ssh_private_key_path)
    try:
        ssh.wait_for_connectivity()
        emit("Waiting for VPN setup to finish")
        ssh.wait_for_path(REMOTE_DONE_PATH)
        local_path = request.output_dir / f"{request.droplet_name}.ovpn"
        emit("Downloading OpenVPN profile")
        downloaded = ssh.download_file(REMOTE_PROFILE_PATH, local_path)
    finally:
        ssh.close()

    emit(f"VPN profile saved: {downloaded}")
    return VpnProfile(
        server_ip=droplet.ip_address,
        remote_path=REMOTE_PROFILE_PATH,
        local_path=downloaded,
    )
