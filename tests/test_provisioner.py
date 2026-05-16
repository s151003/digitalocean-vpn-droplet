from pathlib import Path

from digitalocean_client import DropletInfo
from provisioner import ProvisionRequest, provision_vpn
from vpn_setup import REMOTE_DONE_PATH, REMOTE_PROFILE_PATH


class FakeCloud:
    def __init__(self) -> None:
        self.created = {}

    def create_vpn_droplet(self, **kwargs):
        self.created = kwargs
        return DropletInfo(id=123, name=kwargs["name"], status="new", ip_address=None)

    def get_droplet(self, droplet_id: int) -> DropletInfo:
        return DropletInfo(id=droplet_id, name="vpn", status="active", ip_address="203.0.113.10")


class FakeSsh:
    instances = []

    def __init__(self, hostname: str, user_name: str, private_key: str) -> None:
        self.hostname = hostname
        self.user_name = user_name
        self.private_key = private_key
        self.waited_for_path = None
        self.closed = False
        FakeSsh.instances.append(self)

    def wait_for_connectivity(self) -> None:
        return None

    def wait_for_path(self, remote_path: str) -> None:
        self.waited_for_path = remote_path

    def download_file(self, remote_path: str, local_path: str | Path) -> Path:
        assert remote_path == REMOTE_PROFILE_PATH
        destination = Path(local_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text("client profile", encoding="utf-8")
        return destination

    def close(self) -> None:
        self.closed = True


def test_provision_vpn_orchestrates_cloud_and_ssh(tmp_path: Path) -> None:
    FakeSsh.instances = []
    cloud = FakeCloud()
    events = []
    request = ProvisionRequest(
        api_token="token",
        region_slug="sgp1",
        size_slug="s-1vcpu-1gb",
        ssh_key_id=42,
        ssh_private_key_path="id_rsa",
        droplet_name="vpn-test",
        output_dir=tmp_path,
    )

    profile = provision_vpn(request, cloud=cloud, ssh_factory=FakeSsh, progress=events.append)

    assert cloud.created["region"] == "sgp1"
    assert cloud.created["size_slug"] == "s-1vcpu-1gb"
    assert cloud.created["ssh_key_ids"] == [42]
    assert "#cloud-config" in cloud.created["user_data"]
    assert profile.server_ip == "203.0.113.10"
    assert profile.local_path.read_text(encoding="utf-8") == "client profile"
    assert FakeSsh.instances[0].waited_for_path == REMOTE_DONE_PATH
    assert FakeSsh.instances[0].closed is True
    assert "Creating Droplet" in events
