from __future__ import annotations

import socket
import time
from pathlib import Path

import paramiko


class SSH:
    def __init__(self, hostname: str, user_name: str, private_key: str, port: int = 22):
        self.hostname = hostname
        self.user_name = user_name
        self.private_key = private_key
        self.port = port
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    def connect(self, timeout: int = 15) -> bool:
        self.client.connect(
            self.hostname,
            port=self.port,
            username=self.user_name,
            key_filename=self.private_key,
            timeout=timeout,
            banner_timeout=timeout,
            auth_timeout=timeout,
        )
        return True

    def wait_for_connectivity(self, timeout_seconds: int = 300, interval_seconds: int = 10) -> None:
        deadline = time.monotonic() + timeout_seconds
        last_error: Exception | None = None
        while time.monotonic() < deadline:
            try:
                self.connect()
                return
            except (OSError, socket.error, paramiko.SSHException) as exc:
                last_error = exc
                time.sleep(interval_seconds)
        raise TimeoutError(f"SSH did not become available: {last_error}")

    def execute_command(self, command: str, timeout: int = 60) -> tuple[int, str, str]:
        stdin, stdout, stderr = self.client.exec_command(command, timeout=timeout)
        exit_code = stdout.channel.recv_exit_status()
        return exit_code, stdout.read().decode("utf-8", errors="replace"), stderr.read().decode(
            "utf-8", errors="replace"
        )

    def path_exists(self, remote_path: str) -> bool:
        exit_code, _, _ = self.execute_command(f"test -e {remote_path}", timeout=15)
        return exit_code == 0

    def wait_for_path(self, remote_path: str, timeout_seconds: int = 900, interval_seconds: int = 15) -> None:
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            if self.path_exists(remote_path):
                return
            time.sleep(interval_seconds)
        raise TimeoutError(f"Timed out waiting for {remote_path}")

    def download_file(self, remote_path: str, local_path: str | Path) -> Path:
        destination = Path(local_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with self.client.open_sftp() as sftp:
            sftp.get(remote_path, str(destination))
        return destination

    def close(self) -> None:
        self.client.close()
