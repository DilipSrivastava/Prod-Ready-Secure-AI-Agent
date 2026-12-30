
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, ValidationError


class StrictToolInput(BaseModel):

    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )


class CustomerLookupInput(StrictToolInput):

    customer_id: int = Field(gt=0)


class OrderLookupInput(StrictToolInput):

    order_id: int = Field(gt=0)


class CustomerSearchInput(StrictToolInput):

    email: str = Field(min_length=5, max_length=254)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):

        email_pattern = (
            r"^[A-Za-z0-9._%+-]+@"
            r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        )

        if not re.fullmatch(email_pattern, value):
            raise ValueError("Invalid email address.")

        return value


class ToolValidationError(Exception):
    """Raised when tool arguments fail validation."""
    pass


def validate_tool_arguments(schema, arguments: dict) -> dict:
    """
    Validate LLM-generated tool arguments against
    a predefined Pydantic schema.
    """

    try:

        validated_arguments = schema.model_validate(
            arguments,
            strict=True
        )

        return validated_arguments.model_dump()

    except ValidationError as error:

        raise ToolValidationError(
            "Invalid tool arguments. Tool execution blocked."
        ) from error


def validate_customer_lookup(arguments: dict) -> dict:

    return validate_tool_arguments(
        CustomerLookupInput,
        arguments
    )


def validate_order_lookup(arguments: dict) -> dict:

    return validate_tool_arguments(
        OrderLookupInput,
        arguments
    )


def validate_customer_search(arguments: dict) -> dict:

    return validate_tool_arguments(
        CustomerSearchInput,
        arguments
    )
