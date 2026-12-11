from unittest.mock import patch

import pytest
import requests

from ru.hse.OperationResponse import OperationResponse as R
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client


@pytest.mark.parametrize("body", [0, 42, -1.25, "строка|с разделителем", None])
def test_response_round_trip(body):
    result = R.from_string(R(R.SUCCEED, body).to_result_string())
    assert result.code == R.SUCCEED
    assert result.body == body


def test_nested_response():
    result = R.from_string("4|3|0|1|a|b")
    assert result.body.body == "a|b"
    assert result.to_result_string() == "4|3|0|1|a|b"
    assert str(result.body) == "SUCCEED[a|b]"


@pytest.mark.parametrize("raw", ["", "-1", "0|2|%%%", "0|4|abc", "0|1"])
def test_invalid_response(raw):
    assert R.from_string(raw).code == R.UNDEFINED_ERROR


def test_post_timeout():
    api = ApiClient("https://example.invalid")
    with patch("requests.post", side_effect=requests.Timeout) as post:
        assert api.withdraw("user", 5, 1.5).code == R.CONNECTION_ERROR
        post.assert_called_once_with(
            "https://example.invalid/account/withdraw",
            json={"login": "user", "session": 5, "amount": 1.5},
            timeout=(3, 10),
        )


def test_public_client_api():
    client = Client("https://example.invalid", None)
    manager = client.get_account_manager()
    with patch("ru.hse.client.ApiClient.ping") as probe:
        probe.return_value.is_alive = True
        assert manager.server_auth_data.ping("localhost", 2)
        probe.assert_called_once_with("localhost", count=2, privileged=False)


@pytest.mark.parametrize(
    "response,code",
    [
        (R.ACCOUNT_MANAGER_RESPONSE, R.ALREADY_LOGGED),
        (R.NO_USER_INCORRECT_PASSWORD_RESPONSE, R.NO_USER_INCORRECT_PASSWORD),
        (R.UNDEFINED_ERROR_RESPONSE, R.UNDEFINED_ERROR),
        (R.SUCCEED_RESPONSE, R.SUCCEED),
        (R.NO_MONEY_RESPONSE, R.NO_MONEY),
        (R.ENCODING_ERROR_RESPONSE, R.ENCODING_ERROR),
        (R.ALREADY_INITIATED_RESPONSE, R.ALREADY_INITIATED),
    ],
)
def test_public_responses(response, code):
    assert response.code == code
    assert response.body is None
