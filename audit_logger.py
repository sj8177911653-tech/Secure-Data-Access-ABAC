
import logging
import os
import json
from datetime import datetime

os.makedirs("logs", exist_ok=True)

logger = logging.getLogger("ABAC_Audit")
logger.setLevel(logging.INFO)

if not logger.handlers:
    file_handler = logging.FileHandler(
        "logs/access_audit.log",
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(message)s"
    )

    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


def log_access(user, resource, action, environment, result):
    audit_record = {
        "timestamp": datetime.now().isoformat(),
        "user_id": user.get("user_id"),
        "user_name": user.get("name"),
        "department": user.get("department"),
        "tenant_id": user.get("tenant_id"),
        "resource": resource,
        "action": action,
        "secure_connection": environment.get("secure_connection"),
        "decision": result.get("decision"),
        "reasons": result.get("reasons")
    }

    logger.info(json.dumps(audit_record))

    return audit_record


def get_audit_logs():
    log_file = "logs/access_audit.log"

    if not os.path.exists(log_file):
        return []

    records = []

    with open(log_file, "r", encoding="utf-8") as file:
        for line in file:
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    return records
