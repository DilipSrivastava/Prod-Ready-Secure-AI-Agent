
from pydantic import BaseModel, ConfigDict, Field, field_validator, ValidationError


# Maximum allowed user input length
MAX_INPUT_LENGTH = 5000


class UserInput(BaseModel):
#configure how Pydantic should validate the input.
    model_config = ConfigDict( 
        strict=True, #Enables strict type validation.
        str_strip_whitespace=True #Removes leading and trailing whitespace
    )

    message: str = Field( #The input must be a string.
        min_length=1, #message must contain at least one character
        max_length=MAX_INPUT_LENGTH #cannot exceed the maximum length
    )

    @field_validator("message") #- execute this method when validating the message field.
    @classmethod #makes this a class method.
    def validate_message(cls, value):

        if "\x00" in value:
            raise ValueError("Null bytes are not allowed.")

        # Allow normal text, tabs and line breaks.
        # Reject other control characters.
        for character in value:
            if (
                ord(character) < 32
                and character not in ("\n", "\r", "\t")
            ):
                raise ValueError(
                    "Input contains invalid control characters."
                )

        return value


class InputValidationError(Exception):
    """Raised when user input fails security validation."""
    pass


def validate_user_input(user_message: str) -> str:
    """
    Validate user input before sending it to the AI agent.

    Returns:
        Validated and normalized user message.

    Raises:
        InputValidationError: If validation fails.
    """

    try:

        validated_input = UserInput(
            message=user_message
        )

        return validated_input.message

    except ValidationError as error:

        raise InputValidationError(
            "Invalid input. Please provide a valid message."
        ) from error
