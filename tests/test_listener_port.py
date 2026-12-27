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
from unittest import mock

import pytest
from pdudaemon import listener

CONFIG = {"pdus": {"pdu1": {"driver": "localcmdline"}}}


def request(port):
    data = {"hostname": ["pdu1"], "port": [port]}
    return listener.parse_http(data, "/power/control/on")


def run(args):
    daemon = mock.Mock()
    daemon.runners = {"pdu1": mock.Mock()}
    daemon.runners["pdu1"].do_job_async = mock.AsyncMock(return_value=True)
    result = asyncio.run(listener.process_request(args, CONFIG, daemon))
    return result, daemon.runners["pdu1"].do_job_async


@pytest.mark.parametrize("port", ["1", "12", "usb1", "port_a", "a-b.c:1"])
def test_valid_port(port):
    result, job = run(request(port))

    assert result is True
    job.assert_called_once_with(port, "on")


@pytest.mark.parametrize("port", ["1'; id; echo '", "1;id", "$(id)", "`id`", "1 2", ""])
def test_invalid_port(port):
    result, job = run(request(port))

    assert result is False
    job.assert_not_called()
