import os
import time
from tempfile import TemporaryDirectory
import socket
import pytest
from subprocess import Popen, PIPE, TimeoutExpired
from shutil import which
from pathlib import Path
from uuid import uuid4

from ru.hse.client.Client import Client


def _wait_ready(process, log):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if process.poll() is not None:
            break
        if "Server is running on" in log.read_text(errors="replace"):
            return
        time.sleep(0.1)
    raise RuntimeError(log.read_text(errors="replace"))


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield server_url
            return

        java = which("java")
        if not java:
            raise RuntimeError("Java 17+ is required")
        server_dir = Path(__file__).resolve().parents[4] / "server"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]

        with TemporaryDirectory() as tmp:
            log = Path(tmp) / "server.log"
            with log.open("w") as output, Popen(
                [java, "-jar", "HomeTask04Java.jar", str(port)],
                cwd=server_dir,
                stdin=PIPE,
                stdout=output,
                text=True,
            ) as process:
                try:
                    _wait_ready(process, log)
                    if process.poll() is not None:
                        raise RuntimeError("Java server exited during startup")
                    yield f"http://127.0.0.1:{port}"
                finally:
                    try:
                        process.communicate("stop\n", timeout=5)
                    except TimeoutExpired:
                        process.kill()
                        process.communicate()

    @pytest.fixture(autouse=True)
    def create_client(self, server_for_tests):
        self.client = Client(server_for_tests, None)

    def test_client_register_success(self):
        # arrange
        rand_value = uuid4().hex[:8]
        login = f"loginRegisterCorrect_{rand_value}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert type(account.active_session) is int

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        rand_value = uuid4().hex[:8]
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert type(account.active_session) is int

        self.client.logout(account)
