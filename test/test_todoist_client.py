import os
import unittest
from unittest.mock import Mock, patch

from engine.integrations.todoist_client import REQUEST_TIMEOUT_SECONDS, TodoistClient


class TodoistClientTimeoutTests(unittest.TestCase):
    def setUp(self):
        self._old_token = os.environ.get("TODOIST_API_TOKEN")
        os.environ["TODOIST_API_TOKEN"] = "test-token"

    def tearDown(self):
        if self._old_token is None:
            os.environ.pop("TODOIST_API_TOKEN", None)
        else:
            os.environ["TODOIST_API_TOKEN"] = self._old_token

    def _response(self, payload=None):
        response = Mock()
        response.content = b"{}" if payload is not None else b""
        response.json.return_value = payload if payload is not None else {}
        response.raise_for_status.return_value = None
        return response

    def test_get_uses_timeout(self):
        client = TodoistClient()
        with patch("engine.integrations.todoist_client.requests.get", return_value=self._response({})) as request:
            client._make_request("GET", "projects")

        request.assert_called_once()
        self.assertEqual(request.call_args.kwargs["timeout"], REQUEST_TIMEOUT_SECONDS)

    def test_post_uses_timeout(self):
        client = TodoistClient()
        with patch("engine.integrations.todoist_client.requests.post", return_value=self._response({})) as request:
            client._make_request("POST", "tasks", {"content": "x"})

        request.assert_called_once()
        self.assertEqual(request.call_args.kwargs["timeout"], REQUEST_TIMEOUT_SECONDS)

    def test_put_uses_timeout(self):
        client = TodoistClient()
        with patch("engine.integrations.todoist_client.requests.put", return_value=self._response({})) as request:
            client._make_request("PUT", "tasks/1", {"content": "x"})

        request.assert_called_once()
        self.assertEqual(request.call_args.kwargs["timeout"], REQUEST_TIMEOUT_SECONDS)

    def test_delete_uses_timeout(self):
        client = TodoistClient()
        with patch("engine.integrations.todoist_client.requests.delete", return_value=self._response()) as request:
            client._make_request("DELETE", "tasks/1")

        request.assert_called_once()
        self.assertEqual(request.call_args.kwargs["timeout"], REQUEST_TIMEOUT_SECONDS)


if __name__ == "__main__":
    unittest.main()
