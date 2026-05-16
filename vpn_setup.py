from __future__ import annotations

import textwrap


REMOTE_PROFILE_PATH = "/root/client.ovpn"
REMOTE_DONE_PATH = "/var/log/openvpn-setup.done"
OPENVPN_PORT = 1194
OPENVPN_PROTOCOL = "udp"


def render_openvpn_cloud_init(client_name: str = "client") -> str:
    """Render cloud-init that performs a non-interactive OpenVPN install."""
    safe_client = "".join(ch for ch in client_name if ch.isalnum() or ch in ("-", "_")) or "client"
    return textwrap.dedent(
        f"""\
        #cloud-config
        package_update: true
        package_upgrade: false
        runcmd:
          - |
            set -eux
            export AUTO_INSTALL=y
            export APPROVE_INSTALL=y
            export APPROVE_IP=y
            export IPV6_SUPPORT=n
            export PORT_CHOICE=1
            export PROTOCOL_CHOICE=1
            export DNS=1
            export COMPRESSION_ENABLED=n
            export CUSTOMIZE_ENC=n
            export CLIENT={safe_client}
            export PASS=1
            curl -fsSL https://raw.githubusercontent.com/Nyr/openvpn-install/master/openvpn-install.sh -o /root/openvpn-install.sh
            chmod 700 /root/openvpn-install.sh
            bash /root/openvpn-install.sh
            test -f /root/{safe_client}.ovpn
            cp /root/{safe_client}.ovpn {REMOTE_PROFILE_PATH}
            chmod 600 {REMOTE_PROFILE_PATH}
            date --iso-8601=seconds > {REMOTE_DONE_PATH}
        """
    )
