# Implementation Plan: GUI Droplet VPN Provisioning

**Branch**: `001-gui-droplet-vpn` | **Date**: 2026-05-17 | **Spec**: `specs/001-gui-droplet-vpn/spec.md`
**Input**: Feature specification from `/specs/001-gui-droplet-vpn/spec.md`

## Summary

Build a wxPython desktop app that creates a DigitalOcean Droplet in a user-selected region, installs OpenVPN through cloud-init, waits for setup completion over SSH, downloads the generated `.ovpn` profile, and displays the connection details.

## Technical Context

**Language/Version**: Python 3.10+
**Primary Dependencies**: wxPython, python-digitalocean, paramiko
**Storage**: Local `output/` directory for generated OpenVPN profiles
**Testing**: pytest for service-level tests
**Target Platform**: Desktop Python app on Windows/macOS/Linux
**Project Type**: Desktop GUI app with service modules
**Performance Goals**: GUI remains responsive while cloud operations run for multiple minutes
**Constraints**: Avoid storing API tokens at rest in v1; avoid real DigitalOcean calls in automated tests
**Scale/Scope**: Single-user local tool provisioning one VPN Droplet at a time

## Constitution Check

- User-visible behavior is specified before implementation.
- Core cloud behavior is testable without real DigitalOcean credentials through service boundaries.
- Security-sensitive values are not persisted by default.
- External provisioning is observable through progress events and recoverable errors.

## Project Structure

### Documentation

```text
specs/001-gui-droplet-vpn/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md
```

### Source Code

```text
digitalocean_client.py
vpn_setup.py
ssh.py
provisioner.py
main.py
tests/
```

**Structure Decision**: Keep the existing small repository as a single Python desktop project and replace sample-style scripts with focused modules.

## Complexity Tracking

No constitution violations.
