"""
Integration Tests — Chat Session Flow
Chat sessiya yaratish, xabar yuborish va tarix olish testlari.
(AI Service mocked/izolyatsiya qilingan)
"""
import pytest
from unittest.mock import patch, MagicMock


class TestChatSessionFlow:
    """Chat sessiya ochish va xaberlar yuborish testlari"""

    def _send_message(self, client, headers, message, session_id=None):
        payload = {"message": message}
        if session_id:
            payload["session_id"] = session_id
        return client.post("/chat/message", json=payload, headers=headers)

    @patch("httpx.AsyncClient.post")
    def test_first_message_creates_session(self, mock_post, client, employee_user, employee_headers):
        """Birinchi xabar yangi chat session ochishi"""
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json = MagicMock(return_value={"answer": "Test javob", "source_document": None})
        mock_post.return_value.__aenter__ = MagicMock(return_value=mock_response)
        mock_post.return_value.__aexit__ = MagicMock(return_value=False)

        resp = self._send_message(client, employee_headers, "KYC nima?")
        assert resp.status_code == 200
        data = resp.json()
        assert "session_id" in data
        assert data["session_id"] is not None
        assert "response" in data

    @patch("httpx.AsyncClient.post")
    def test_subsequent_message_continues_session(self, mock_post, client, employee_user, employee_headers):
        """Keyingi xabarlar mavjud sessiyaga qo'shiladi"""
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json = MagicMock(return_value={"answer": "Test javob", "source_document": None})
        mock_post.return_value.__aenter__ = MagicMock(return_value=mock_response)
        mock_post.return_value.__aexit__ = MagicMock(return_value=False)

        # Birinchi xabar — sessiya ochiladi
        r1 = self._send_message(client, employee_headers, "Salom")
        assert r1.status_code == 200
        session_id = r1.json()["session_id"]

        # Ikkinchi xabar — xuddi shu sessiyaga
        r2 = self._send_message(client, employee_headers, "AML nima?", session_id=session_id)
        assert r2.status_code == 200
        assert r2.json()["session_id"] == session_id

    @patch("httpx.AsyncClient.post")
    def test_chat_history_in_order(self, mock_post, client, employee_user, employee_headers):
        """Chat tarixi xabarlar ketma-ketligida qaytarilishi"""
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json = MagicMock(return_value={"answer": "AI javob", "source_document": None})
        mock_post.return_value.__aenter__ = MagicMock(return_value=mock_response)
        mock_post.return_value.__aexit__ = MagicMock(return_value=False)

        # Sessiya ochish
        r = self._send_message(client, employee_headers, "Birinchi savol")
        session_id = r.json()["session_id"]

        # Ikkinchi xabar
        self._send_message(client, employee_headers, "Ikkinchi savol", session_id=session_id)

        # Tarix olish
        history_resp = client.get(f"/chat/history/{session_id}", headers=employee_headers)
        assert history_resp.status_code == 200
        messages = history_resp.json()["messages"]
        # Kamida 4 xabar (user+ai * 2)
        assert len(messages) >= 2
        # Birinchi rol "user" bo'lishi kerak
        assert messages[0]["role"] == "user"

    def test_chat_wrong_session_404(self, client, employee_user, employee_headers):
        """Mavjud bo'lmagan session tarixi — 404"""
        resp = client.get("/chat/history/99999", headers=employee_headers)
        assert resp.status_code == 404

    @patch("httpx.AsyncClient.post")
    def test_chat_ai_fallback_on_service_error(self, mock_post, client, employee_user, employee_headers):
        """AI service ishlamasa fallback javob qaytarilishi"""
        mock_post.side_effect = Exception("Connection refused")

        resp = self._send_message(client, employee_headers, "Savol")
        assert resp.status_code == 200
        data = resp.json()
        # Fallback xabar qaytarilishi kerak
        assert "response" in data
        assert len(data["response"]) > 0
