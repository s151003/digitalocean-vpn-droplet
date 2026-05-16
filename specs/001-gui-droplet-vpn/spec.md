# Feature Specification: GUI Droplet VPN Provisioning

**Feature Branch**: `001-gui-droplet-vpn`
**Created**: 2026-05-17
**Status**: Draft
**Input**: User description: "GUIでリージョンを選択してDigitalOceanのDropletを作成してVPNを構築して接続情報をゲットして接続できる"

## User Scenarios & Testing

### User Story 1 - Select a Region and Create a VPN Droplet (Priority: P1)

The user enters a DigitalOcean API token, loads available regions and SSH keys, selects a region, and starts provisioning a Droplet that will become a VPN server.

**Why this priority**: Without reliable Droplet creation from the GUI, the product has no core value.

**Independent Test**: Mock the DigitalOcean API and verify the GUI/service requests a Droplet with the selected region, SSH key, VPN tag, and cloud-init user data.

**Acceptance Scenarios**:

1. **Given** a valid API token, **When** the user loads options, **Then** regions, sizes, and SSH keys are available for selection.
2. **Given** selected region, size, and SSH key, **When** the user clicks provision, **Then** the app creates one tagged Droplet using the selected values.

---

### User Story 2 - Build VPN Automatically and Retrieve Connection File (Priority: P1)

After the Droplet is active, the app waits for SSH, waits for the VPN setup marker, and downloads the generated OpenVPN client profile.

**Why this priority**: The user asked for a finished VPN setup and connection information, not just a server.

**Independent Test**: Mock SSH/SFTP and verify the app waits for `/root/client.ovpn`, downloads it, and reports the local file path.

**Acceptance Scenarios**:

1. **Given** a newly created Droplet with an IPv4 address, **When** SSH becomes available, **Then** the app polls for VPN setup completion.
2. **Given** the remote profile exists, **When** retrieval runs, **Then** `client.ovpn` is saved locally and shown in the GUI.

---

### User Story 3 - Show Progress and Recover from Errors (Priority: P2)

The user can see provisioning progress and actionable errors, including token failure, missing SSH key, Droplet creation failure, SSH timeout, and VPN setup timeout.

**Why this priority**: Cloud provisioning can take minutes and fails in ways that need clear recovery paths.

**Independent Test**: Force each service error and verify the GUI status text and controls return to a usable state.

**Acceptance Scenarios**:

1. **Given** invalid credentials, **When** options are loaded, **Then** the app displays an authentication error.
2. **Given** SSH never becomes available, **When** provisioning times out, **Then** the app reports the timeout without freezing the GUI.

## Edge Cases

- No SSH keys exist in the DigitalOcean account.
- Selected region does not support the selected size.
- Droplet is created but has no public IPv4 address yet.
- SSH is slow to become available after the Droplet status is `active`.
- VPN installation fails and no profile is produced.
- The local output directory is not writable.

## Requirements

### Functional Requirements

- **FR-001**: System MUST provide a GUI for entering a DigitalOcean API token.
- **FR-002**: System MUST load available DigitalOcean regions, sizes, and account SSH keys.
- **FR-003**: User MUST be able to choose the target region from the GUI before creating a Droplet.
- **FR-004**: System MUST create a Droplet with the selected region, size, SSH key, VPN tag, and cloud-init user data.
- **FR-005**: System MUST wait until the Droplet has a public IPv4 address.
- **FR-006**: System MUST wait for SSH availability before retrieving VPN artifacts.
- **FR-007**: System MUST retrieve an OpenVPN `.ovpn` client profile from the Droplet.
- **FR-008**: System MUST show progress and errors without freezing the GUI.
- **FR-009**: System MUST save retrieved connection files under a local `output/` directory.
- **FR-010**: System SHOULD allow the user to open the generated `.ovpn` profile with the system default application.

### Key Entities

- **ProvisionRequest**: API token, region slug, size slug, SSH key id, Droplet name, local output directory.
- **DropletInfo**: Droplet id, name, region, status, IPv4 address.
- **VpnProfile**: local profile path, remote profile path, server IP, protocol, port.
- **ProvisionEvent**: timestamped status message emitted during provisioning.

## Success Criteria

### Measurable Outcomes

- **SC-001**: A user can start from the GUI and produce a local `.ovpn` file without manually SSHing into the Droplet.
- **SC-002**: The GUI remains responsive during the full provisioning process.
- **SC-003**: Unit tests cover cloud-init generation and the provisioning orchestration path with mocked services.
- **SC-004**: README documents installation, DigitalOcean token requirements, and the manual VPN client import step.

## Assumptions

- The v1 VPN implementation is OpenVPN.
- The user already has at least one SSH key registered in DigitalOcean.
- The user has a local OpenVPN-compatible client installed to connect with the generated `.ovpn` file.
- Real cloud end-to-end verification requires the user's DigitalOcean token and is not run automatically in tests.
