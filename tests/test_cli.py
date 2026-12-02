"""Numeric configuration must fail before the proxy starts listening."""
import pathlib
import subprocess
import unittest

BINARY = pathlib.Path(__file__).resolve().parents[1] / "build" / "cinderproxy"


class NumericOptionTests(unittest.TestCase):
    def test_invalid_numeric_options(self):
        options = ("--listen", "--backend-port", "--timeout", "--rate-limit",
                   "--rate-window", "--workers", "--health-interval")
        for option in options:
            for value in ("8oops", "", "1.5", " 8", "999999999999999999999999", "4294967304"):
                with self.subTest(option=option, value=value):
                    process = subprocess.Popen(
                        [str(BINARY), option, value], stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, text=True,
                    )
                    try:
                        _, stderr = process.communicate(timeout=0.5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.communicate()
                        self.fail("invalid option started the proxy")
                    self.assertEqual(process.returncode, 2)
                    self.assertIn("invalid config", stderr)


if __name__ == "__main__":
    unittest.main()
