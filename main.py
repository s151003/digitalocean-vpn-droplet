from __future__ import annotations

import os
import subprocess
import sys
import threading
from pathlib import Path

import wx

from digitalocean_client import DigitalOceanClient, Option, SshKeyOption
from provisioner import ProvisionRequest, VpnProfile, provision_vpn


APP_TITLE = "DigitalOcean VPN Droplet"


class ProvisionFrame(wx.Frame):
    def __init__(self) -> None:
        super().__init__(None, title=APP_TITLE, size=(760, 620))
        self.regions: list[Option] = []
        self.sizes: list[Option] = []
        self.ssh_keys: list[SshKeyOption] = []
        self.profile: VpnProfile | None = None
        self._build_ui()
        self.Centre()

    def _build_ui(self) -> None:
        panel = wx.Panel(self)
        root = wx.BoxSizer(wx.VERTICAL)

        form = wx.FlexGridSizer(rows=0, cols=2, vgap=10, hgap=12)
        form.AddGrowableCol(1, 1)

        self.token = wx.TextCtrl(panel, style=wx.TE_PASSWORD)
        self.name = wx.TextCtrl(panel, value="vpn-droplet")
        self.region = wx.Choice(panel)
        self.size = wx.Choice(panel)
        self.ssh_key = wx.Choice(panel)
        self.private_key = wx.FilePickerCtrl(panel, message="Select SSH private key")
        self.output_dir = wx.DirPickerCtrl(panel, message="Select output directory")
        self.output_dir.SetPath(str(Path.cwd() / "output"))

        self._add_row(form, panel, "DigitalOcean token", self.token)
        self._add_row(form, panel, "Droplet name", self.name)
        self._add_row(form, panel, "Region", self.region)
        self._add_row(form, panel, "Size", self.size)
        self._add_row(form, panel, "SSH key", self.ssh_key)
        self._add_row(form, panel, "Private key", self.private_key)
        self._add_row(form, panel, "Output directory", self.output_dir)

        button_row = wx.BoxSizer(wx.HORIZONTAL)
        self.load_button = wx.Button(panel, label="Load Options")
        self.provision_button = wx.Button(panel, label="Provision VPN")
        self.open_button = wx.Button(panel, label="Open Profile")
        self.provision_button.Disable()
        self.open_button.Disable()
        button_row.Add(self.load_button, 0, wx.RIGHT, 8)
        button_row.Add(self.provision_button, 0, wx.RIGHT, 8)
        button_row.Add(self.open_button, 0)

        self.log = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.HSCROLL)

        root.Add(form, 0, wx.EXPAND | wx.ALL, 16)
        root.Add(button_row, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 16)
        root.Add(self.log, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 16)
        panel.SetSizer(root)

        self.load_button.Bind(wx.EVT_BUTTON, self.on_load_options)
        self.provision_button.Bind(wx.EVT_BUTTON, self.on_provision)
        self.open_button.Bind(wx.EVT_BUTTON, self.on_open_profile)

    def _add_row(self, form: wx.FlexGridSizer, panel: wx.Panel, label: str, control: wx.Window) -> None:
        form.Add(wx.StaticText(panel, label=label), 0, wx.ALIGN_CENTER_VERTICAL)
        form.Add(control, 1, wx.EXPAND)

    def append_log(self, message: str) -> None:
        self.log.AppendText(message + os.linesep)

    def set_busy(self, busy: bool) -> None:
        self.load_button.Enable(not busy)
        self.provision_button.Enable(not busy and bool(self.regions and self.sizes and self.ssh_keys))

    def on_load_options(self, _event: wx.CommandEvent) -> None:
        token = self.token.GetValue().strip()
        if not token:
            wx.MessageBox("Enter a DigitalOcean API token first.", APP_TITLE, wx.OK | wx.ICON_WARNING)
            return
        self.set_busy(True)
        self.append_log("Loading DigitalOcean options")

        def worker() -> None:
            try:
                client = DigitalOceanClient(token)
                regions = client.list_regions()
                sizes = client.list_sizes()
                ssh_keys = client.list_ssh_keys()
                wx.CallAfter(self.apply_options, regions, sizes, ssh_keys)
            except Exception as exc:
                wx.CallAfter(self.fail_operation, f"Failed to load options: {exc}")

        threading.Thread(target=worker, daemon=True).start()

    def apply_options(
        self,
        regions: list[Option],
        sizes: list[Option],
        ssh_keys: list[SshKeyOption],
    ) -> None:
        self.regions = regions
        self.sizes = sizes
        self.ssh_keys = ssh_keys
        self.region.Set([f"{item.slug} - {item.name}" for item in regions])
        self.size.Set([item.name for item in sizes])
        self.ssh_key.Set([f"{item.name} ({item.id})" for item in ssh_keys])
        if regions:
            self.region.SetSelection(0)
        if sizes:
            default_size = next((index for index, item in enumerate(sizes) if item.slug == "s-1vcpu-1gb"), 0)
            self.size.SetSelection(default_size)
        if ssh_keys:
            self.ssh_key.SetSelection(0)
        self.append_log(f"Loaded {len(regions)} regions, {len(sizes)} sizes, {len(ssh_keys)} SSH keys")
        if not ssh_keys:
            self.append_log("No DigitalOcean SSH keys found. Add one before provisioning.")
        self.set_busy(False)

    def on_provision(self, _event: wx.CommandEvent) -> None:
        try:
            request = self.build_request()
        except ValueError as exc:
            wx.MessageBox(str(exc), APP_TITLE, wx.OK | wx.ICON_WARNING)
            return

        self.profile = None
        self.open_button.Disable()
        self.set_busy(True)
        self.append_log("Starting VPN provisioning")

        def worker() -> None:
            try:
                profile = provision_vpn(
                    request,
                    progress=lambda message: wx.CallAfter(self.append_log, message),
                )
                wx.CallAfter(self.finish_provisioning, profile)
            except Exception as exc:
                wx.CallAfter(self.fail_operation, f"Provisioning failed: {exc}")

        threading.Thread(target=worker, daemon=True).start()

    def build_request(self) -> ProvisionRequest:
        if self.region.GetSelection() == wx.NOT_FOUND:
            raise ValueError("Select a region.")
        if self.size.GetSelection() == wx.NOT_FOUND:
            raise ValueError("Select a size.")
        if self.ssh_key.GetSelection() == wx.NOT_FOUND:
            raise ValueError("Select an SSH key.")
        private_key = self.private_key.GetPath()
        if not private_key:
            raise ValueError("Select the matching SSH private key.")
        token = self.token.GetValue().strip()
        name = self.name.GetValue().strip() or "vpn-droplet"
        return ProvisionRequest(
            api_token=token,
            region_slug=self.regions[self.region.GetSelection()].slug,
            size_slug=self.sizes[self.size.GetSelection()].slug,
            ssh_key_id=self.ssh_keys[self.ssh_key.GetSelection()].id,
            ssh_private_key_path=private_key,
            droplet_name=name,
            output_dir=Path(self.output_dir.GetPath()),
        )

    def finish_provisioning(self, profile: VpnProfile) -> None:
        self.profile = profile
        self.append_log(f"Server: {profile.server_ip}:{profile.port}/{profile.protocol}")
        self.append_log(f"Profile ready: {profile.local_path}")
        self.open_button.Enable()
        self.set_busy(False)

    def fail_operation(self, message: str) -> None:
        self.append_log(message)
        self.set_busy(False)

    def on_open_profile(self, _event: wx.CommandEvent) -> None:
        if not self.profile:
            return
        path = str(self.profile.local_path)
        if sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])


def main() -> None:
    app = wx.App(False)
    frame = ProvisionFrame()
    frame.Show()
    app.MainLoop()


if __name__ == "__main__":
    main()
