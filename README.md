# Secure Data Access Layer with Attribute-Based Access Control (ABAC)

## 1. Project Overview
This project demonstrates a secure data access layer using Attribute-Based Access Control (ABAC). It controls access to different database resources based on user attributes such as role, department, security clearance, tenant ID, and environment conditions.

## 2. Problem Statement
In multi-tenant organizations, different users should access only the data they are authorized to view. Traditional role-based access control may not be sufficient for complex access requirements.

This project demonstrates how ABAC evaluates multiple attributes before granting or denying access.

## 3. Objectives
- Implement attribute-based access control.
- Restrict access based on department and security clearance.
- Demonstrate tenant-based data filtering.
- Support read, write, and delete access decisions.
- Maintain audit logs of access requests.
- Provide a web-based dashboard for testing access decisions.

## 4. Technologies Used
- Python
- Flask
- SQLite
- Pandas
- NumPy
- HTML
- CSS
- JSON

## 5. Project Architecture
The application follows this flow:

1. User selects a user identity, resource, and action.
2. Flask receives the access request.
3. The Policy Decision Point (PDP) evaluates the user's attributes and environment.
