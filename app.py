
from flask import Flask, render_template, request
import json

from policy_engine import evaluate_access
from database import initialize_database, fetch_table_data
from audit_logger import log_access, get_audit_logs

app = Flask(__name__)
app.secret_key = "abac-development-secret-key"

# Initialize database
initialize_database()


def load_users():
    with open("users.json", "r", encoding="utf-8") as file:
        return json.load(file)["users"]


@app.route("/", methods=["GET", "POST"])
def dashboard():

    users = load_users()

    tables = [
        "sales",
        "finance",
        "employees",
        "customers"
    ]

    actions = [
        "read",
        "write",
        "delete"
    ]

    result = None
    records = []
    selected_user = ""
    selected_table = ""
    selected_action = "read"

    if request.method == "POST":

        user_id = request.form.get("user_id")
        selected_table = request.form.get("resource")
        selected_action = request.form.get("action")

        user = next(
            (u for u in users if u["user_id"] == user_id),
            None
        )

        if (
            user is None
            or selected_table not in tables
            or selected_action not in actions
        ):
            result = {
                "decision": "DENY",
                "reasons": ["Invalid user, resource or action"]
            }

        else:
            selected_user = user_id

            # Environment attributes
            environment = {
                "tenant_id": user["tenant_id"],
                "secure_connection": True
            }

            # Evaluate ABAC policies
            result = evaluate_access(
                user,
                selected_table,
                selected_action,
                environment
            )

            # Log every valid access request
            log_access(
                user,
                selected_table,
                selected_action,
                environment,
                result
            )

            # Fetch records only after authorization
            if result["decision"] == "ALLOW":

                if selected_action == "read":

                    # Admin can see all departments
                    department_filter = (
                        None if user["role"] == "admin"
                        else user["department"]
                    )

                    records = fetch_table_data(
                        selected_table,
                        tenant_id=user["tenant_id"],
                        department=department_filter
                    )

                else:
                    result["reasons"] = [
                        "Access authorized. "
                        "Write/Delete operation is simulated only."
                    ]

    logs = get_audit_logs()[-20:][::-1]

    return render_template(
        "dashboard.html",
        users=users,
        tables=tables,
        actions=actions,
        result=result,
        records=records,
        logs=logs,
        selected_user=selected_user,
        selected_table=selected_table,
        selected_action=selected_action
    )


if __name__ == "__main__":
    app.run(debug=True)
