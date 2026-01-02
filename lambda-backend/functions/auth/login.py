import json
from common.database import DatabaseSession
from common.models.user import User


def handler(event, context):
    """Login by email - returns user ID and role (no password for now)."""
    try:
        body = json.loads(event.get("body") or "{}")
        email = body.get("email")

        if not email:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Email is required"})
            }

        with DatabaseSession() as db:
            user = db.query(User).filter(User.email == email).first()

            if not user:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "User not found"})
                }

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps(user.to_dict())
            }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
