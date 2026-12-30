
from database import search_customer, get_customer_by_id

from security.tool_validator import (
    validate_customer_search,
    validate_customer_lookup
)


def mask_customer_data(customer):
    """
    Mask sensitive customer information before
    returning customer records to the LLM.
    """

    customer_id, name, email, phone = customer

    return {
        "customer_id": customer_id,
        "name": "[CUSTOMER_NAME]",
        "email": "[EMAIL_ADDRESS]",
        "phone": "[PHONE_NUMBER]"
    }


def search_customers(arguments: dict) -> list:
    """
    Search customers using their email address.

    Tool arguments are validated before database access.
    Customer PII is masked before returning results.
    """

    validated_arguments = validate_customer_search(arguments)

    email = validated_arguments["email"]

    customers = search_customer(email)

    return [
        mask_customer_data(customer)
        for customer in customers
    ]


def get_customer_details(arguments: dict) -> dict:
    """
    Retrieve customer details using customer ID.

    Sensitive customer information is masked
    before returning the result to the LLM.
    """

    validated_arguments = validate_customer_lookup(arguments)

    customer_id = validated_arguments["customer_id"]

    customer = get_customer_by_id(customer_id)

    if not customer:
        return {
            "found": False,
            "message": "Customer not found."
        }

    return {
        "found": True,
        "customer": mask_customer_data(customer)
    }
