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

from pdudaemon import listener

CONFIG = {
    "pdus": {"pdu1": {"driver": "localcmdline"}},
    "aliases": {
        "dev1": {"hostname": "pdu1", "port": 3},
        "bmc": {"hostname": "pdu1"},
    },
}


def run(data):
    args = listener.parse_http(data, "/power/control/on")
    daemon = mock.Mock()
    daemon.runners = {"pdu1": mock.Mock()}
    daemon.runners["pdu1"].do_job_async = mock.AsyncMock(return_value=True)
    result = asyncio.run(listener.process_request(args, CONFIG, daemon))
    return result, daemon.runners["pdu1"].do_job_async


def test_alias_with_port():
    result, job = run({"alias": ["dev1"]})

    assert result is True
    job.assert_called_once_with(3, "on")


def test_alias_without_port():
    result, job = run({"alias": ["bmc"]})

    assert result is True
    job.assert_called_once_with(None, "on")


def test_hostname_without_port():
    result, job = run({"hostname": ["pdu1"]})

    assert result is False
    job.assert_not_called()


def test_alias_and_port():
    result, job = run({"alias": ["bmc"], "port": ["1"]})

    assert result is False
    job.assert_not_called()
