"""Lightweight configure/structural checks (does not emulate the private auth provider)."""
from pathlib import Path
import subprocess
import tempfile
import unittest
import shutil

ROOT = Path(__file__).resolve().parents[1]


class AuthIntegrationTests(unittest.TestCase):
    def test_local_provider_is_selected(self):
        if shutil.which("cmake") is None:
            self.skipTest("cmake not installed")
        with tempfile.TemporaryDirectory() as work:
            work = Path(work)
            provider = work / "authorized-provider-placeholder"
            provider.mkdir()
            (provider / "CMakeLists.txt").write_text(
                'cmake_minimum_required(VERSION 3.15)\nmessage(STATUS "CONFIG_TEST_PROVIDER")\n'
            )
            completed = subprocess.run(
                ["cmake", "-S", str(ROOT / "external/client-auth"),
                 "-B", str(work / "build"),
                 f"-DCOD4X_CLIENT_AUTH_SOURCE_DIR={provider}"],
                capture_output=True, text=True
            )
            self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
            self.assertIn("CONFIG_TEST_PROVIDER", completed.stdout + completed.stderr)

    def test_invalid_provider_is_rejected(self):
        if shutil.which("cmake") is None:
            self.skipTest("cmake not installed")
        with tempfile.TemporaryDirectory() as work:
            work = Path(work)
            completed = subprocess.run(
                ["cmake", "-S", str(ROOT / "external/client-auth"),
                 "-B", str(work / "build"),
                 f"-DCOD4X_CLIENT_AUTH_SOURCE_DIR={work / 'missing'}"],
                capture_output=True, text=True
            )
            self.assertNotEqual(completed.returncode, 0)
            self.assertIn("must point to an authorized client-auth", completed.stdout + completed.stderr)

    def test_ticket_and_status_guards_present(self):
        client = (ROOT / "src/cl_main.c").read_text()
        steam = (ROOT / "external/steam_api/src/steam_interface.cpp").read_text()
        self.assertIn('Cmd_AddCommand("authstatus", CL_AuthStatus_f);', client)
        self.assertIn('Steam authentication: no valid Steam ID available', client)
        self.assertIn('Com_SteamClientApi_CancelAuthTicket();', client)
        self.assertIn('uint32 writtenlen = 0;', steam)
        self.assertIn('writtenlen > (uint32)buflen', steam)


if __name__ == "__main__":
    unittest.main()
