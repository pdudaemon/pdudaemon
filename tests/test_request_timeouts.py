#!/usr/bin/python3

#  This program is free software; you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation; either version 2 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
#  MA 02110-1301, USA.

import ast
import pathlib

import pytest
from pdudaemon.drivers.driver import REQUEST_TIMEOUT
from pdudaemon.drivers.esphome import ESPHomeHTTP

DRIVERS = pathlib.Path(__file__).parent.parent / "pdudaemon" / "drivers"
CALLS = {"get", "post", "put", "create_connection"}


def calls_without_timeout(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in CALLS
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id in ("requests", "socket")
                and not any(k.arg == "timeout" for k in node.keywords)):
            yield "%s:%d" % (path.name, node.lineno)


def test_network_calls_have_a_timeout():
    missing = [c for p in sorted(DRIVERS.glob("*.py")) for c in calls_without_timeout(p)]
    assert missing == []


@pytest.mark.parametrize("settings, timeout", [
    ({}, REQUEST_TIMEOUT),
    ({"timeout": 120}, 120),
    ({"timeout": "2.5"}, 2.5),
])
def test_timeout_setting(mocker, settings, timeout):
    post = mocker.patch("pdudaemon.drivers.esphome.requests.post")
    post.return_value.status_code = 200
    pdu = ESPHomeHTTP("pdu1", settings)

    pdu.port_interaction("on", "relay")

    assert post.call_args.kwargs["timeout"] == timeout
