# SPDX-License-Identifier: MIT
"""Rails: loopback guard + plane runtimes registry."""
from ..core import BIND, FLAGS, PROTOCOL
PLANES={"os":11,"vault":4,"notes":4,"media":3,"cad":3,"stock":3}  # 28 adopted pack93: Land26/Sea27/goldend28 os
def loopback_ok(host,origin=None): return host in (BIND,"localhost") and (origin is None or BIND in origin or "localhost" in origin)
def rail_status(plane): return {"plane":plane,"pins":PLANES.get(plane,0),"bind":BIND,"protocol":PROTOCOL,"flags":dict(FLAGS)}
