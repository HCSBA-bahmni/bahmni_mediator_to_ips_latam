import ast
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock


class FeedSessionTest(TestCase):
    def setUp(self):
        source = ast.parse(Path(__file__).with_name("feed-watcher.py").read_text(encoding="utf-8"))
        function = next(node for node in source.body if isinstance(node, ast.FunctionDef) and node.name == "get_feed")
        self.namespace = {
            "FEED_URL": "https://example.test/openmrs/ws/atomfeed/encounter/recent",
            "OPENMRS_USER": "feed-test",
            "OPENMRS_PASS": "fixture",
            "DEBUG_FEED_RESPONSE": False,
            "feedparser": Mock(),
            "requests": Mock(),
            "print": Mock(),
        }
        exec(compile(ast.Module(body=[function], type_ignores=[]), "feed-watcher.py", "exec"), self.namespace)
        manager = self.namespace["requests"].Session.return_value
        self.connection = Mock()
        manager.__enter__ = Mock(return_value=self.connection)
        manager.__exit__ = Mock(return_value=False)

    def test_reuses_authenticated_session_for_atom_feed(self):
        login = Mock()
        login.json.return_value = {"authenticated": True}
        feed = SimpleNamespace(status_code=200, text="<feed/>", headers={"Content-Type": "application/atom+xml"})
        self.connection.get.side_effect = [login, feed]
        self.namespace["get_feed"]()
        calls = self.connection.get.call_args_list
        self.assertEqual(calls[0].args, ("https://example.test/openmrs/ws/rest/v1/session",))
        self.assertEqual(calls[0].kwargs["auth"], ("feed-test", "fixture"))
        self.assertEqual(calls[1].args, (self.namespace["FEED_URL"],))
        self.assertNotIn("auth", calls[1].kwargs)
        self.assertEqual([call.kwargs["verify"] for call in calls], ["/run/certs/his225-ca.pem"] * 2)
        self.namespace["feedparser"].parse.assert_called_once_with("<feed/>")

    def test_skips_feed_if_credentials_are_rejected(self):
        self.connection.get.return_value.json.return_value = {"authenticated": False}
        self.assertIsNone(self.namespace["get_feed"]())
        self.connection.get.assert_called_once()
        self.namespace["feedparser"].parse.assert_not_called()
