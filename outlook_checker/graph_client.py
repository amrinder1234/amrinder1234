import time

import requests

from outlook_checker.auth import get_access_token

BASE_URL = "https://graph.microsoft.com/v1.0"
MAX_RETRIES = 3


class GraphClient:
    def __init__(self):
        self.token = get_access_token()
        self._user_email = None

    def _headers(self):
        return {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}

    def _request(self, method, url, **kwargs):
        for attempt in range(MAX_RETRIES):
            resp = requests.request(method, url, headers=self._headers(), **kwargs)
            if resp.status_code == 401:
                self.token = get_access_token()
                continue
            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", 5))
                time.sleep(retry_after)
                continue
            if resp.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            resp.raise_for_status()
            return resp.json() if resp.content else {}
        resp.raise_for_status()
        return {}

    def get_user_email(self):
        if self._user_email:
            return self._user_email
        data = self._request("GET", f"{BASE_URL}/me", params={"$select": "mail,userPrincipalName"})
        self._user_email = (data.get("mail") or data.get("userPrincipalName", "")).lower()
        return self._user_email

    def get_unread_emails(self, top=25):
        params = {
            "$filter": "isRead eq false",
            "$orderby": "receivedDateTime desc",
            "$select": "id,subject,from,receivedDateTime,bodyPreview,body,toRecipients,ccRecipients,conversationId,importance",
            "$top": top,
        }
        data = self._request("GET", f"{BASE_URL}/me/messages", params=params)
        return data.get("value", [])

    def get_conversation_senders(self, conversation_id):
        params = {
            "$filter": f"conversationId eq '{conversation_id}'",
            "$select": "from",
            "$top": 50,
        }
        data = self._request("GET", f"{BASE_URL}/me/messages", params=params)
        senders = []
        for msg in data.get("value", []):
            addr = msg.get("from", {}).get("emailAddress", {}).get("address", "")
            senders.append(addr.lower())
        return senders

    def create_draft_reply(self, message_id, body_text):
        url = f"{BASE_URL}/me/messages/{message_id}/createReply"
        reply = self._request("POST", url)
        draft_id = reply.get("id")
        if not draft_id:
            return None
        patch_url = f"{BASE_URL}/me/messages/{draft_id}"
        self._request("PATCH", patch_url, json={
            "body": {"contentType": "text", "content": body_text}
        })
        return draft_id
