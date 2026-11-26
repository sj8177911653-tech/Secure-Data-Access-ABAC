

import json
from datetime import datetime


def load_policies():
    with open("policies.json", "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_access(user, resource, action, environment):

    policies = load_policies()
    reasons = []

    resources = policies["resources"]
    env_policy = policies["environment"]
    clearance_levels = policies["clearance_levels"]
    allowed_actions = policies["actions"]

    # 1. Check active user
    if not user.get("active", False):
        reasons.append("User account is inactive")

    # 2. Check resource
    if resource not in resources:
        reasons.append("Invalid resource")

    # 3. Check tenant isolation
    if user.get("tenant_id") != environment.get("tenant_id"):
        reasons.append("Tenant isolation violation")

    # 4. Check secure connection
    if env_policy["require_secure_connection"]:
        if not environment.get("secure_connection", False):
            reasons.append("Secure connection required")

    # 5. Check action
    if action not in allowed_actions:
        reasons.append("Action not permitted")

    # 6. Check environment time
    current_hour = datetime.now().hour

    start = env_policy["allowed_start_hour"]
    end = env_policy["allowed_end_hour"]

    if not (start <= current_hour < end):
        reasons.append("Access outside permitted hours")

    # 7. Check resource attributes
    if resource in resources:

        resource_policy = resources[resource]

        required_clearance = clearance_levels[
            resource_policy["classification"]
        ]

        user_clearance = clearance_levels.get(
            user.get("clearance"), 0
        )

        if user_clearance < required_clearance:
            reasons.append("Insufficient security clearance")

        # 8. Department authorization
        if user.get("department") != resource_policy["department"]:
            if user.get("role") != "admin":
                reasons.append("Department access denied")

    # 9. Final decision
    decision = (
        "ALLOW" if len(reasons) == 0
        else policies["default_decision"]
    )

    return {
        "decision": decision,
        "reasons": reasons if reasons else [
            "All ABAC policies satisfied"
        ]
    }

    # 5. Check allowed action
    if action not in ["read", "write", "delete"]:
        reasons.append("Invalid action")

    # 6. Check access time
    current_hour = datetime.now().hour

    if not (8 <= current_hour < 20):
        reasons.append("Access allowed only between 8 AM and 8 PM")

    # 7. Check resource attributes
    if resource in TABLE_POLICIES:
        resource_policy = TABLE_POLICIES[resource]

        required_level = CLEARANCE_LEVELS[
            resource_policy["classification"]
        ]

        user_level = CLEARANCE_LEVELS.get(
            user.get("clearance"), 0
        )

        if user_level < required_level:
            reasons.append("Insufficient security clearance")

        # Department-based access
        if user.get("department") != resource_policy["department"]:
            if user.get("role") != "admin":
                reasons.append("Department access denied")

    # 8. Admin access exception for department
    # Admin must still satisfy tenant, account and environment checks.

    decision = "ALLOW" if not reasons else "DENY"

    return {
        "decision": decision,
        "reasons": reasons if reasons else ["All access policies satisfied"]
    }
