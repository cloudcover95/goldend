#!/usr/bin/env python3
"""Set rlimits, then exec the real command. Runs inside the sandbox."""
import os, resource, sys

mem_mb = int(os.environ.get("BENCH_MEM_MB", "1536"))
cpu_s = int(os.environ.get("BENCH_CPU_S", "120"))
resource.setrlimit(resource.RLIMIT_AS, (mem_mb * 1024 * 1024, mem_mb * 1024 * 1024))
resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 5))
resource.setrlimit(resource.RLIMIT_FSIZE, (64 * 1024 * 1024, 64 * 1024 * 1024))
resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
resource.setrlimit(resource.RLIMIT_NPROC, (256, 256))
resource.setrlimit(resource.RLIMIT_STACK, (64 * 1024 * 1024, 64 * 1024 * 1024))
os.environ.setdefault("HOME", "/tmp")
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
os.environ.setdefault("PYTHONNOUSERSITE", "1")
argv = sys.argv[1:]
if argv and argv[0] == "--":
    argv = argv[1:]
os.execvp(argv[0], argv)
