
# tools/refund_tools.py

from backend.tools.order_tools import get_order


# Store refund requests during application runtime.
REFUND_REQUESTS = {}


def check_refund_eligibility(order_id: str) -> dict:
    """
    Check whether an order is eligible for a refund.

    Sample policy:
    - Delivered orders can request a refund.
    - Processing and shipped orders need to be delivered first.
    - Unknown orders are not eligible.
    """

    if not isinstance(order_id, str) or not order_id.strip():
        return {
            "success": False,
            "eligible": False,
            "message": "Order ID is required.",
        }

    order_id = order_id.strip().upper()
    result = get_order(order_id)

    if not result["success"]:
        return {
            "success": False,
            "eligible": False,
            "message": result["message"]
        }

    order = result["details"]
    status = order["status"].lower()

    if status == "delivered":
        return {
            "success": True,
            "eligible": True,
            "order_id": order_id.upper(),
            "refund_amount": order["amount"],
            "message": "This order is eligible for a refund request."
        }

    return {
        "success": True,
        "eligible": False,
        "order_id": order_id.upper(),
        "message": (
            "This order is not currently eligible for a refund. "
            "The product must be delivered first."
        )
    }


def request_refund(
    order_id: str,
    reason: str,
    requester_id: str = "",
) -> dict:
    """
    Create a refund request.
    Human approval is required before processing.
    """

    order_id = order_id.strip().upper() if isinstance(order_id, str) else ""
    reason = reason.strip() if isinstance(reason, str) else ""

    if not order_id:
        return {
            "success": False,
            "eligible": False,
            "message": "Order ID is required.",
        }
    if not reason:
        return {
            "success": False,
            "eligible": False,
            "message": "A refund reason is required.",
        }

    eligibility = check_refund_eligibility(order_id)

    if not eligibility["eligible"]:
        return eligibility

    request_id = f"REF{len(REFUND_REQUESTS) + 1001}"

    REFUND_REQUESTS[request_id] = {
        "order_id": order_id.upper(),
        "reason": reason,
        "requester_id": requester_id.strip() if isinstance(requester_id, str) else "",
        "amount": eligibility["refund_amount"],
        "status": "Pending Approval"
    }

    return {
        "success": True,
        "request_id": request_id,
        "order_id": order_id.upper(),
        "amount": eligibility["refund_amount"],
        "status": "Pending Approval",
        "message": (
            "Refund request created successfully. "
            "Human approval is required before processing."
        )
    }


def approve_refund(
    request_id: str,
    approved_by: str,
    role: str = "",
) -> dict:
    """
    Approve a pending refund request.
    """

    from backend.governance.permissions import permission_manager

    permission = permission_manager.approve_refund_permission(role)
    if not permission["allowed"]:
        return {
            "success": False,
            "status": "Rejected",
            "message": permission["message"],
        }

    request_id = request_id.strip().upper() if isinstance(request_id, str) else ""
    approved_by = approved_by.strip() if isinstance(approved_by, str) else ""
    request = REFUND_REQUESTS.get(request_id)

    if not request:
        return {
            "success": False,
            "message": "Refund request not found."
        }

    if request["status"] != "Pending Approval":
        return {
            "success": False,
            "message": "This refund request has already been reviewed."
        }

    if not approved_by:
        return {
            "success": False,
            "message": "Approver identity is required."
        }

    requester_id = request.get("requester_id", "")
    if requester_id and requester_id.strip().lower() == approved_by.lower():
        return {
            "success": False,
            "status": "Rejected",
            "message": "The requester cannot approve their own refund.",
        }

    request["status"] = "Approved"
    request["approved_by"] = approved_by

    return {
        "success": True,
        "request_id": request_id,
        "status": "Approved",
        "approved_by": approved_by,
        "message": "Refund request approved."
    }

def get_refund_request(request_id: str):
    request_id = request_id.strip().upper()

    refund = REFUND_REQUESTS.get(request_id)

    if not refund:
        return {
            "success": False,
            "message": f"No refund request found with ID {request_id}."
        }

    return {
        "success": True,
        "request": refund
    }
