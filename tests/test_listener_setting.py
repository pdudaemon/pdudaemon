from types import SimpleNamespace

import pytest

from pdudaemon import PDUDaemon
from pdudaemon.httplistener import HTTPListener


def pdudaemon(option, setting):
    daemon = {"hostname": "localhost"}
    if setting:
        daemon["listener"] = setting
    return PDUDaemon(SimpleNamespace(listener=option), {"daemon": daemon, "pdus": {}})


@pytest.mark.parametrize("option,setting", [
    (None, None),
    (None, "http"),
    ("http", "http"),
])
def test_listener_is_http(option, setting):
    assert isinstance(pdudaemon(option, setting).listener, HTTPListener)


@pytest.mark.parametrize("option,setting", [
    (None, "tcp"),
    ("tcp", "http"),
    (None, "htpp"),
])
def test_unsupported_listener_exits(option, setting):
    with pytest.raises(SystemExit):
        pdudaemon(option, setting)
