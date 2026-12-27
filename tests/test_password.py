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


import asyncio
import logging
from unittest import mock

import aiohttp
import pytest
from pdudaemon.httplistener import HTTPListener
from pdudaemon.tcplistener import TCPListener

URL = "/power/control/on?hostname=pdu1&port=1"


def get(password, url=URL, headers=None):
    config = {"daemon": {"hostname": "127.0.0.1", "port": 0}, "pdus": {"pdu1": {}}}
    if password:
        config["daemon"]["password"] = password

    async def run():
        http = HTTPListener(config, mock.Mock())
        await http.start()
        try:
            port = http.apprunner.addresses[0][1]
            async with aiohttp.ClientSession() as session:
                async with session.get("http://127.0.0.1:%d%s" % (port, url), headers=headers) as resp:
                    return resp.status
        finally:
            await http.shutdown()

    with mock.patch("pdudaemon.listener.process_request", mock.AsyncMock(return_value=True)) as req:
        status = asyncio.run(run())
    return status, req


def test_no_password_configured():
    status, req = get(None)

    assert status == 200
    req.assert_called_once()


@pytest.mark.parametrize(
    "url, headers",
    [
        (URL, {"Authorization": "Bearer secret"}),
        (URL + "&password=secret", None),
    ],
)
def test_correct_password(url, headers):
    status, req = get("secret", url, headers)

    assert status == 200
    req.assert_called_once()


@pytest.mark.parametrize(
    "url, headers",
    [
        (URL, None),
        (URL, {"Authorization": "Bearer wrong"}),
        (URL, {"Authorization": "secret"}),
        (URL + "&password=wrong", None),
        (URL + "&password=secret", {"Authorization": "Bearer wrong"}),
    ],
)
def test_wrong_password(url, headers):
    status, req = get("secret", url, headers)

    assert status == 401
    req.assert_not_called()


def test_password_not_logged(caplog):
    with caplog.at_level(logging.DEBUG):
        get("s3cret", URL + "&password=s3cret")
        get("s3cret", URL + "&password=guess42")

    assert "s3cret" not in caplog.text
    assert "guess42" not in caplog.text


def test_tcp_refused_with_password():
    config = {"daemon": {"hostname": "localhost", "password": "s3cret"}, "pdus": {"pdu1": {}}}
    tcp = TCPListener(config, mock.Mock())

    with mock.patch("pdudaemon.listener.process_request", mock.AsyncMock(return_value=True)) as req:
        assert asyncio.run(tcp.insert_request("pdu1 1 on")) is False
    req.assert_not_called()
