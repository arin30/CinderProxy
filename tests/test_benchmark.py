"""Benchmark client concurrency must respect the server's worker limit."""
import contextlib
import importlib.util
import io
import pathlib
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "cinder_benchmark", pathlib.Path(__file__).resolve().parents[1] / "tools" / "benchmark.py"
)
benchmark = importlib.util.module_from_spec(spec)
spec.loader.exec_module(benchmark)


class WorkerLimitTests(unittest.TestCase):
    def test_server_workers_are_bounded_without_changing_client_concurrency(self):
        for concurrency, expected in ((1, 8), (128, 128), (129, 128), (256, 128)):
            with self.subTest(concurrency=concurrency), \
                    patch.object(benchmark, "REQUESTS", 1), \
                    patch.object(benchmark, "CONCURRENCY", concurrency), \
                    patch.object(benchmark, "wait_ready"), \
                    patch.object(benchmark, "stop_process"), \
                    patch.object(benchmark, "one_request", return_value=(200, 1.0)), \
                    patch.object(benchmark.subprocess, "Popen") as start, \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                benchmark.main()
                arguments = start.call_args_list[1].args[0]
                self.assertEqual(arguments[arguments.index("--workers") + 1], str(expected))
                self.assertIn(f"concurrency:    {concurrency}", output.getvalue())


if __name__ == "__main__":
    unittest.main()
