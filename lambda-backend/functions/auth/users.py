import json
from common.database import DatabaseSession
from common.models.user import User, UserRole


def handler(event, context):
    """List users with optional role filtering.

    Query params:
    - roles: comma-separated list of roles to filter by (e.g., "cco,sales_lead")
    """
    try:
        query_params = event.get("queryStringParameters") or {}

        with DatabaseSession() as db:
            query = db.query(User)

            # Filter by roles if provided
            roles_param = query_params.get("roles")
            if roles_param:
                role_names = [r.strip().lower() for r in roles_param.split(",")]
                valid_roles = []
                for role_name in role_names:
                    try:
                        valid_roles.append(UserRole(role_name))
                    except ValueError:
                        pass  # Skip invalid role names

                if valid_roles:
                    query = query.filter(User.role.in_(valid_roles))

            users = query.order_by(User.name).all()

            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "users": [user.to_dict() for user in users]
                })
            }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
