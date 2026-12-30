
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from security.pii_masking import mask_pii, detect_pii


MAX_OUTPUT_LENGTH = 10000


class LLMOutput(BaseModel):

    model_config = ConfigDict(strict=True)

    response: str = Field(
        min_length=1,
        max_length=MAX_OUTPUT_LENGTH
    )


class OutputValidationError(Exception):
    """Raised when LLM output fails security validation."""
    pass


def validate_llm_output(llm_response: str) -> str:
    """
    Validate LLM response before returning it to the user.

    Detects and masks PII to prevent sensitive data leakage.
    """

    try:

        validated_output = LLMOutput(
            response=llm_response
        )

        response = validated_output.response

        # Detect PII in LLM-generated response
        detected_pii = detect_pii(response)

        if detected_pii:

            # Mask detected sensitive information
            response = mask_pii(response)

        return response

    except ValidationError as error:

        raise OutputValidationError(
            "The AI generated an invalid response."
        ) from error

    except Exception as error:

        raise OutputValidationError(
            "Unable to securely validate the AI response."
        ) from error
