from unittest.mock import patch, MagicMock
from monitor import check_status, monitor_api
import pytest
import urllib.error
import sqlite3
import pytest
from database import save_result
from history import show_statistics

def test_success_status():
    assert check_status(200) is True
    assert check_status(201) is True


def test_error_status():
    assert check_status(404) is False
    assert check_status(500) is False

@pytest.mark.parametrize("status_code, expected", [
    (199, False),
    (200, True),
    (299, True),
    (300, False)
])
def test_boundary_status(status_code, expected):
    assert check_status(status_code) is expected


def test_monitor_success():
    mock_response=MagicMock()
    mock_response.status=200
    with patch("monitor.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.return_value.__enter__.return_value = mock_response
        result = monitor_api("https://github.com")
        assert result[1]==200

def test_monitor_http_error():
    error = urllib.error.HTTPError(
    url="https://example.com",
    code=404,
    msg="Not Found",
    hdrs=None,
    fp=None
    )
    
    with patch("monitor.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.side_effect = error
        result = monitor_api("https://example.com")
        assert result[1]==404

def test_monitor_network_error():
    error = urllib.error.URLError("Simulated DNS error")
    with patch("monitor.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.side_effect = error
        result = monitor_api("https://example.com")
        assert result[3]=="NETWORK_ERROR"

def test_monitor_timeout():
    error = TimeoutError("Simulated timeout")
    with patch("monitor.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.side_effect = error
        result = monitor_api("https://example.com")
        assert result[3]=="TIMEOUT"

def test_monitor_url_timeout():
    error = urllib.error.URLError(TimeoutError("Simulated timeout"))
    with patch("monitor.urllib.request.urlopen") as mock_urlopen:
        mock_urlopen.side_effect = error
        result = monitor_api("https://example.com")
        assert result[3]=="TIMEOUT"

def test_save_result(tmp_path):
    test_db = tmp_path / "test_faultlab.db"
    save_result("https://github.com", 200, 54.02, db_path=test_db)
    conn=sqlite3.connect(test_db)
    cur=conn.cursor()
    cur.execute(""" SELECT url, status_code, response_time_ms FROM api_checks""")
    row= cur.fetchone()
    conn.close()
    assert row == ("https://github.com", 200, 54.02)

def test_save_network_error(tmp_path):
    test_db = tmp_path / "test_faultlab.db"
    save_result(
    "https://example.invalid",
    None,
    30.19,
    "NETWORK_ERROR",
    db_path=test_db
    )
    conn=sqlite3.connect(test_db)
    cur=conn.cursor()
    cur.execute(""" SELECT url, status_code, error_type FROM api_checks""")
    row= cur.fetchone()
    conn.close()
    assert row == ("https://example.invalid", None, "NETWORK_ERROR")

def test_save_timeout(tmp_path):
    test_db = tmp_path / "test_faultlab.db"
    save_result(
    "https://example.com",
    None,
    5000.0,
    "TIMEOUT",
    db_path=test_db
    )
    conn=sqlite3.connect(test_db)
    cur=conn.cursor()
    cur.execute(""" SELECT error_type FROM api_checks""")
    row= cur.fetchone()
    conn.close()
    assert row[0] == "TIMEOUT"

def test_show_statistics(tmp_path, capsys):
    test_db = tmp_path / "test_faultlab.db"

    save_result("https://github.com", 200, 50.0, db_path=test_db)

    show_statistics(db_path=test_db)
    captured = capsys.readouterr()
    assert "Success rate:  100.0 %" in captured.out
    assert "Checks:  1" in captured.out
    assert "https://github.com" in captured.out
    