"""Checks for bench/_limit.py: rlimits are applied before exec, args pass through.

Runs only local child processes. Stdlib only, no network.
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

LIMIT = str(Path(__file__).resolve().parents[1] / "_limit.py")

SHOW = (
    "import os, resource, sys;"
    "print(resource.getrlimit(resource.RLIMIT_AS)[0] // (1024*1024),"
    " resource.getrlimit(resource.RLIMIT_CPU)[0],"
    " resource.getrlimit(resource.RLIMIT_FSIZE)[0] // (1024*1024),"
    " resource.getrlimit(resource.RLIMIT_NOFILE)[0],"
    " resource.getrlimit(resource.RLIMIT_CORE)[0],"
    " resource.getrlimit(resource.RLIMIT_NPROC)[0],"
    " os.environ.get('PYTHONDONTWRITEBYTECODE'), sys.argv[1:])"
)


class LimitWrapper(unittest.TestCase):
    def test_default_limits_and_arg_passthrough(self):
        env = {k: v for k, v in os.environ.items()
               if k not in ("BENCH_MEM_MB", "BENCH_CPU_S")}
        out = subprocess.run([sys.executable, LIMIT, "--", sys.executable, "-c", SHOW, "a", "b"],
                             capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.split(),
                         ["1536", "120", "64", "256", "0", "256", "1", "['a',", "'b']"])

    def test_env_overrides(self):
        env = dict(os.environ, BENCH_MEM_MB="512", BENCH_CPU_S="30")
        out = subprocess.run([sys.executable, LIMIT, sys.executable, "-c", SHOW],
                             capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.split()[:2], ["512", "30"])

    def test_memory_cap_enforced(self):
        env = dict(os.environ, BENCH_MEM_MB="96")
        out = subprocess.run([sys.executable, LIMIT, "--", sys.executable, "-c",
                              "x = bytearray(300 * 1024 * 1024)"],
                             capture_output=True, text=True, env=env, timeout=60)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("MemoryError", out.stderr)

    def test_home_default_when_unset(self):
        env = {k: v for k, v in os.environ.items() if k != "HOME"}
        out = subprocess.run([sys.executable, LIMIT, "--", sys.executable, "-c",
                              "import os; print(os.environ['HOME'])"],
                             capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "/tmp")


if __name__ == "__main__":
    unittest.main()
