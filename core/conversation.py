"""Conversation token and prompt-history helpers."""

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from core.config import SESSION_TTL


class ConversationTokenError(ValueError):
    """Invalid, malformed or expired conversation access token."""


class ConversationTokens:
    def __init__(self, secret):
        # Keep the original salt and payload for existing valid tokens.
        self.signer = URLSafeTimedSerializer(secret_key=secret, salt="digital-twin-conversations-v1")

    def create(self, conversation_id):
        return self.signer.dumps({"conversation_id": conversation_id})

    def verify(self, authorization):
        if not authorization:
            raise ConversationTokenError("Conversation access token required.")
        scheme, separator, token = authorization.partition(" ")
        if not separator or scheme.lower() != "bearer" or not token.strip():
            raise ConversationTokenError("Invalid authorization header.")
        try:
            payload = self.signer.loads(token.strip(), max_age=SESSION_TTL)
        except SignatureExpired:
            raise ConversationTokenError("Conversation token expired.") from None
        except BadSignature:
            raise ConversationTokenError("Invalid conversation token.") from None

        conversation_id = payload.get("conversation_id") if isinstance(payload, dict) else None
        # Accept legacy signed string IDs, but reject missing or empty IDs.
        if not isinstance(conversation_id, str) or not conversation_id.strip():
            raise ConversationTokenError("Invalid conversation token payload.")
        return conversation_id
