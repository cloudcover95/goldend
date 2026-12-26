# SPDX-License-Identifier: MIT
# goldend — Local-First Agent x Swarm x AGI Forward Trit Protocol Gate (127.0.0.1 only)

.PHONY: all build-c test bench gate clean

all: gate

build-c:
	python3 -c "import sys; sys.path.insert(0, 'src'); from goldend.trit_pack import ensure_native_lib; print(ensure_native_lib())"

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

bench:
	PYTHONPATH=src python3 benchmarks/bench_goldend_tiers.py

gate:
	PYTHONPATH=src python3 -m goldend.cli --selftest
	PYTHONPATH=src python3 -m goldend.mcp_stdio --selftest
	PYTHONPATH=src python3 -m unittest discover -s tests -v
	PYTHONPATH=src python3 benchmarks/bench_goldend_tiers.py --selftest

clean:
	rm -rf build/ dist/ src/*.egg-info
