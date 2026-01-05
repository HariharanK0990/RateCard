import json
from common.database import DatabaseSession
from common.models.user import User
from common.response import success, error


def handler(event, context):
    """Login by email - returns user ID and role (no password for now)."""
    try:
        body = json.loads(event.get("body") or "{}")
        email = body.get("email")

        if not email:
            return error(400, "Email is required")

        with DatabaseSession() as db:
            user = db.query(User).filter(User.email == email).first()

            if not user:
                return error(404, "User not found")

            return success(user.to_dict())

    except Exception as e:
        return error(500, str(e))
