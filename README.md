# digitalocean-vpn-droplet

Create a DigitalOcean Droplet from a desktop GUI, install OpenVPN during first boot, and download the generated `.ovpn` connection profile.

## Features

- Enter a DigitalOcean API token in the GUI.
- Load available regions, sizes, and account SSH keys.
- Select a region and create a tagged VPN Droplet.
- Install OpenVPN through cloud-init user data.
- Wait for SSH and VPN setup completion.
- Download the generated OpenVPN client profile into `output/`.
- Open the profile with the system default application.

## Requirements

- Python 3.10+
- A DigitalOcean API token with Droplet read/write permissions
- At least one SSH key registered in DigitalOcean
- The local private key that matches the selected DigitalOcean SSH key
- An OpenVPN-compatible client for importing the generated `.ovpn` file

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
python main.py
```

## Usage

1. Paste your DigitalOcean API token.
2. Click `Load Options`.
3. Select the region, size, SSH key, and matching private key file.
4. Click `Provision VPN`.
5. Wait until the log reports the saved `.ovpn` profile.
6. Import the profile into your OpenVPN client.

## Tests

```powershell
python -m pytest
```

Automated tests do not call DigitalOcean or create paid resources. They cover cloud-init generation and the provisioning flow with fakes.

## Spec Kit Artifacts

This implementation was planned with the `github/spec-kit` structure:

- `specs/001-gui-droplet-vpn/spec.md`
- `specs/001-gui-droplet-vpn/plan.md`
- `specs/001-gui-droplet-vpn/research.md`
- `specs/001-gui-droplet-vpn/data-model.md`
- `specs/001-gui-droplet-vpn/quickstart.md`
- `specs/001-gui-droplet-vpn/tasks.md`
