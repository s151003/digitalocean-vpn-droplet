# Research: GUI Droplet VPN Provisioning

## Decision: Use cloud-init for VPN installation

DigitalOcean supports user data during Droplet creation, which is consumed by cloud-init on first boot. This avoids starting with an active Droplet and then racing SSH availability just to launch installation.

**Rationale**: Cloud-init makes Droplet creation and VPN bootstrapping one operation and leaves SSH only for completion checks and profile retrieval.

**Alternative considered**: SSH into the Droplet immediately after creation and run the installer manually. This is more fragile because SSH can be unavailable while the Droplet is still finishing initialization.

## Decision: Retrieve OpenVPN profile over SFTP

The generated `/root/client.ovpn` profile is downloaded via Paramiko SFTP after the setup marker exists.

**Rationale**: The app already uses Paramiko and the user has selected an SSH key for Droplet access.

## Decision: Keep v1 token in memory only

The GUI accepts the DigitalOcean API token but does not persist it.

**Rationale**: This avoids creating a credentials storage feature before the rest of the provisioning flow is proven.

## Decision: Mock cloud providers in tests

Automated tests verify cloud-init rendering and provisioner orchestration using fakes.

**Rationale**: Real DigitalOcean tests would spend money and require user secrets.
