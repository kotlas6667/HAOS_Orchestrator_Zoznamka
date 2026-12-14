"""Regression: unknown/empty last bubble must NOT advance preview cache (Discord miss)."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock

from badoo_bot.badoo_client import BadooClient


class _FakeSettings:
    wait_timeout_sec = 1.0
    page_settle_sec = 0.05
    poll_interval_sec = 0.01
    seen_messages_file = "/tmp/badoo_seen_test.json"


class BadooPreviewCacheSafetyTests(unittest.TestCase):
    def setUp(self) -> None:
        import badoo_bot.badoo_client as mod

        self._mod = mod
        self._real_settings = mod.settings
        mod.settings = _FakeSettings()  # type: ignore[assignment]

    def tearDown(self) -> None:
        self._mod.settings = self._real_settings

    def test_unknown_last_bubble_does_not_advance_cache(self) -> None:
        driver = MagicMock()
        client = BadooClient(driver)

        client._navigate_to_inbox = MagicMock()  # type: ignore[method-assign]
        client._load_preview_cache = MagicMock(  # type: ignore[method-assign]
            return_value={"__meta__": {"bootstrapped": True}, "u1": "stara"}
        )
        client._list_conversations_scrolled = MagicMock(  # type: ignore[method-assign]
            return_value=[{"match_id": "u1", "name": "Anna", "preview": "nova sprava"}]
        )
        client._open_conversation = MagicMock()  # type: ignore[method-assign]
        client._last_message_is_sent = MagicMock(return_value=False)  # type: ignore[method-assign]
        client._last_message_is_received = MagicMock(return_value=False)  # type: ignore[method-assign]
        saved: dict = {}

        def _save(cache: dict) -> None:
            saved.clear()
            saved.update(cache)

        client._save_preview_cache = MagicMock(side_effect=_save)  # type: ignore[method-assign]

        results = client.check_new_messages()

        self.assertEqual(results, [])
        # Old preview must remain so the next poll retries Discord notify.
        self.assertEqual(saved.get("u1"), "stara")

    def test_definitive_ours_advances_cache(self) -> None:
        driver = MagicMock()
        client = BadooClient(driver)

        client._navigate_to_inbox = MagicMock()  # type: ignore[method-assign]
        client._load_preview_cache = MagicMock(  # type: ignore[method-assign]
            return_value={"__meta__": {"bootstrapped": True}, "u1": "stara"}
        )
        client._list_conversations_scrolled = MagicMock(  # type: ignore[method-assign]
            return_value=[{"match_id": "u1", "name": "Anna", "preview": "You: ahoj"}]
        )
        client._open_conversation = MagicMock()  # type: ignore[method-assign]
        client._last_message_is_sent = MagicMock(return_value=True)  # type: ignore[method-assign]
        client._last_message_is_received = MagicMock(return_value=False)  # type: ignore[method-assign]
        saved: dict = {}

        def _save(cache: dict) -> None:
            saved.clear()
            saved.update(cache)

        client._save_preview_cache = MagicMock(side_effect=_save)  # type: ignore[method-assign]

        results = client.check_new_messages()

        self.assertEqual(results, [])
        self.assertEqual(saved.get("u1"), "You: ahoj")

    def test_wait_for_chat_messages_ignores_composer_alone(self) -> None:
        driver = MagicMock()
        # First polls: no bubbles; must keep waiting (composer alone used to return).
        driver.execute_script.side_effect = [
            None,  # _dismiss_popups path may call scripts; keep simple
            0,
            0,
            2,
        ]
        client = BadooClient(driver)
        client._dismiss_popups = MagicMock()  # type: ignore[method-assign]
        client._settle = MagicMock()  # type: ignore[method-assign]
        client._poll_interval = MagicMock(return_value=0.0)  # type: ignore[method-assign]

        # Only bubble-count scripts matter; stub dismiss internals.
        counts = iter([0, 0, 2])

        def _script(src: str, *args: object) -> object:
            if "querySelectorAll" in src:
                return next(counts)
            return None

        driver.execute_script.side_effect = _script
        client._wait_for_chat_messages(timeout=1.0)
        client._settle.assert_called()

    def test_bubble_direction_ignores_container_substring(self) -> None:
        driver = MagicMock()
        bubble = MagicMock()
        bubble.get_attribute.side_effect = lambda name: {
            "data-qa-message-direction": "",
            "data-message-direction": "",
            "class": "message-container wrapping-shown",
        }.get(name, "")
        # Geometry fallback: left of panel center → incoming
        driver.execute_script.return_value = [100.0, 0.0, 400.0]
        client = BadooClient(driver)
        self.assertEqual(client._bubble_direction(bubble), "in")

    def test_unknown_newest_bubble_does_not_fall_back_to_older_out(self) -> None:
        """Hydrating incoming bubble must not classify as 'ours' via older sent msg."""
        driver = MagicMock()
        client = BadooClient(driver)

        older_out = MagicMock()
        older_out.get_attribute.side_effect = lambda name: {
            "data-qa-message-direction": "out",
            "data-message-direction": "out",
            "class": "",
        }.get(name, "")

        newest_unknown = MagicMock()
        newest_unknown.get_attribute.side_effect = lambda name: {
            "data-qa-message-direction": "",
            "data-message-direction": "",
            "class": "message-bubble",
        }.get(name, "")

        client._iter_chat_bubbles = MagicMock(  # type: ignore[method-assign]
            return_value=[older_out, newest_unknown]
        )
        client._bubble_message_payload = MagicMock(  # type: ignore[method-assign]
            side_effect=lambda b: (
                {"type": "text", "text": "nova od nich"}
                if b is newest_unknown
                else {"type": "text", "text": "moja stara"}
            )
        )
        # Geometry also unknown for newest (empty direction from _bubble_direction).
        client._bubble_direction = MagicMock(  # type: ignore[method-assign]
            side_effect=lambda b: "out" if b is older_out else ""
        )

        bubble, direction = client._last_directional_bubble()
        self.assertIs(bubble, newest_unknown)
        self.assertEqual(direction, "")
        self.assertFalse(client._last_message_is_sent())
        self.assertFalse(client._last_message_is_received())

    def test_unknown_newest_does_not_advance_preview_as_ours(self) -> None:
        driver = MagicMock()
        client = BadooClient(driver)

        client._navigate_to_inbox = MagicMock()  # type: ignore[method-assign]
        client._load_preview_cache = MagicMock(  # type: ignore[method-assign]
            return_value={"__meta__": {"bootstrapped": True}, "u1": "stara"}
        )
        client._list_conversations_scrolled = MagicMock(  # type: ignore[method-assign]
            return_value=[{"match_id": "u1", "name": "Anna", "preview": "nova sprava"}]
        )
        client._open_conversation = MagicMock()  # type: ignore[method-assign]
        # Newest bubble unknown while an older out exists — must retry, not advance.
        client._last_message_is_sent = MagicMock(return_value=False)  # type: ignore[method-assign]
        client._last_message_is_received = MagicMock(return_value=False)  # type: ignore[method-assign]
        saved: dict = {}

        def _save(cache: dict) -> None:
            saved.clear()
            saved.update(cache)

        client._save_preview_cache = MagicMock(side_effect=_save)  # type: ignore[method-assign]

        results = client.check_new_messages()
        self.assertEqual(results, [])
        self.assertEqual(saved.get("u1"), "stara")


class BadooIncomingAudioWiringTests(unittest.TestCase):
    def test_badoo_incoming_endpoint_source_forwards_audio_fields(self) -> None:
        # Avoid importing app.main (pulls DiscordNotifier / full registry).
        from pathlib import Path

        source = Path(__file__).resolve().parents[1].joinpath("app/main.py").read_text(
            encoding="utf-8"
        )
        # Locate the Badoo handler block specifically (Elite Date already had audio).
        start = source.index('async def badoo_incoming')
        end = source.index("\n@", start + 1) if "\n@" in source[start + 1 :] else len(source)
        block = source[start:start + (end - start)]
        self.assertIn('message_type = str(data.get("message_type")', block)
        self.assertIn('audio_base64 = str(data.get("audio_base64")', block)
        self.assertIn("message_type=message_type", block)
        self.assertIn("audio_base64=audio_base64", block)
        self.assertIn("audio_content_type=audio_content_type", block)


if __name__ == "__main__":
    unittest.main()
