import json
import unittest
from unittest import mock

from fastapi.testclient import TestClient

import api
from intelligence import assistant as assistant_module


def make_request_payload(**overrides):
    payload = {
        "schemaVersion": 1,
        "requestId": "req-1",
        "conversationId": "conv-1",
        "message": "How can a community reduce plastic waste?",
        "messages": [],
        "capability": "chat",
        "source": "chat",
        "locale": "en",
    }
    payload.update(overrides)
    return payload


class AssistantTestBase(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app)
        self.auth_patcher = mock.patch.object(
            api,
            "verify_firebase_id_token",
            return_value="user-1",
        )
        self.auth_patcher.start()

    def tearDown(self):
        self.auth_patcher.stop()
        self.client.close()


class TestAssistantAuth(AssistantTestBase):
    def test_missing_token_is_rejected(self):
        self.auth_patcher.stop()
        with mock.patch.object(
            assistant_module,
            "verify_firebase_id_token",
            side_effect=assistant_module.AssistantRequestError("Missing", 401),
        ):
            response = self.client.post(
                "/api/assistant", json=make_request_payload()
            )
        self.assertEqual(response.status_code, 401)
        self.auth_patcher.start()

    def test_invalid_token_is_rejected(self):
        self.auth_patcher.stop()
        with mock.patch.object(
            assistant_module,
            "verify_firebase_id_token",
            side_effect=assistant_module.AssistantRequestError("bad", 401),
        ):
            response = self.client.post(
                "/api/assistant",
                json=make_request_payload(),
                headers={"Authorization": "Bearer bad-token"},
            )
        self.assertEqual(response.status_code, 401)
        self.auth_patcher.start()


class TestAssistantValidation(AssistantTestBase):
    def test_wrong_schema_version_rejected(self):
        response = self.client.post(
            "/api/assistant", json=make_request_payload(schemaVersion=99)
        )
        self.assertEqual(response.status_code, 400)

    def test_empty_message_rejected(self):
        response = self.client.post(
            "/api/assistant", json=make_request_payload(message="   ")
        )
        self.assertEqual(response.status_code, 400)

    def test_invalid_history_entry_rejected(self):
        response = self.client.post(
            "/api/assistant",
            json=make_request_payload(
                messages=[{"role": "system", "content": "hi"}]
            ),
        )
        self.assertEqual(response.status_code, 400)


class TestAssistantGeneration(AssistantTestBase):
    def run_success_case(self):
        with mock.patch.object(
            api,
            "generate_assistant_answer",
            return_value="Sort plastics and set up collection points.",
        ):
            return self.client.post(
                "/api/assistant", json=make_request_payload()
            )

    def test_returns_ndjson_event_stream(self):
        response = self.run_success_case()
        self.assertEqual(response.status_code, 200)
        self.assertIn("x-ndjson", response.headers["content-type"])

        events = [
            json.loads(line)
            for line in response.text.strip().splitlines()
        ]
        event_types = [event["type"] for event in events]
        self.assertEqual(event_types, ["activity", "delta", "result"])

        delta_event = events[1]
        self.assertEqual(
            delta_event["text"],
            "Sort plastics and set up collection points."
        )

        result_event = events[2]
        self.assertEqual(result_event["requestId"], "req-1")
        self.assertEqual(
            result_event["result"],
            "Sort plastics and set up collection points."
        )

    def test_gemini_api_key_absent_returns_503(self):
        with mock.patch.dict(
            assistant_module.os.environ, {}, clear=True
        ):
            response = self.client.post(
                "/api/assistant", json=make_request_payload()
            )
        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()
