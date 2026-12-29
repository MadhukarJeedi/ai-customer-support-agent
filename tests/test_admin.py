
from backend.governance.permissions import permission_manager
from backend.tools.refund_tools import (
    request_refund,
    approve_refund
)

# Create a sample refund request.
refund = request_refund(
    "ORD1003",
    "Defective headphones"
)

print("\nREFUND REQUEST:")
print(refund)

request_id = refund["request_id"]

# Test customer permission.
customer_permission = permission_manager.check_permission(
    "customer",
    "approve_refund"
)

print("\nCUSTOMER APPROVAL PERMISSION:")
print(customer_permission)

# Test admin permission.
admin_permission = permission_manager.check_permission(
    "admin",
    "approve_refund"
)

print("\nADMIN APPROVAL PERMISSION:")
print(admin_permission)

# Approve only when admin permission is granted.
if admin_permission["allowed"]:
    approval = approve_refund(
        request_id,
        approved_by="Admin",
        role="admin"
    )

    print("\nADMIN APPROVAL RESULT:")
    print(approval)
