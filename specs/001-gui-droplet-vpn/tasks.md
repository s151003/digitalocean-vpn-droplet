# Tasks: GUI Droplet VPN Provisioning

**Input**: Design documents from `/specs/001-gui-droplet-vpn/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`

## Phase 1: Setup

- [x] T001 Create spec-kit documentation for the feature.
- [x] T002 Add dependency manifest and ignore generated outputs.

## Phase 2: Core Services

- [x] T003 Replace DigitalOcean wrapper with a testable client.
- [x] T004 Add cloud-init OpenVPN setup rendering.
- [x] T005 Extend SSH helper with wait, command status, and SFTP download.
- [x] T006 Add provisioning orchestrator with progress callbacks.

## Phase 3: GUI

- [x] T007 Replace sample GUI with provisioning form.
- [x] T008 Run cloud work in a background thread.
- [x] T009 Display progress, errors, and downloaded profile path.

## Phase 4: Quality

- [x] T010 Add unit tests for cloud-init rendering.
- [x] T011 Add unit tests for provisioning orchestration using fakes.
- [x] T012 Update README with installation and usage.
- [x] T013 Run compile/tests and record limitations.

## Verification Notes

- Syntax check passed with bundled Python.
- Smoke tests for cloud-init rendering and provisioning orchestration passed.
- `python -m pytest` could not run in the bundled runtime because `pytest` is not installed; install `requirements.txt` in a project venv to run the full test command.
