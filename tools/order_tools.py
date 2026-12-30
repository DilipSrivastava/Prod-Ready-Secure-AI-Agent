
from database import get_orders_by_customer_id

from security.tool_validator import validate_customer_lookup


def get_customer_orders(arguments: dict) -> list:
    """
    Retrieve orders associated with a customer.

    Validates customer ID before database access.
    Returns only necessary order information.
    """

    validated_arguments = validate_customer_lookup(arguments)

    customer_id = validated_arguments["customer_id"]

    orders = get_orders_by_customer_id(customer_id)

    if not orders:
        return []

    return [
        {
            "order_id": order[0],
            "product": order[1],
            "amount": order[2],
            "status": order[3]
        }
        for order in orders
    ]
