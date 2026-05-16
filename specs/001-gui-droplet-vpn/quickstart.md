# Quickstart: GUI Droplet VPN Provisioning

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

## Manual Verification

1. Create or confirm an SSH key in DigitalOcean.
2. Start the app and paste a DigitalOcean API token.
3. Click "Load Options".
4. Select a region, size, SSH key, and matching private key path.
5. Click "Provision VPN".
6. Wait until the app saves `output/client.ovpn`.
7. Import `client.ovpn` into an OpenVPN-compatible client.

## Tests

```powershell
python -m pytest
```
