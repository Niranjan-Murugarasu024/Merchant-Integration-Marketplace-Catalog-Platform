from pydantic import ValidationError
from app.schemas.product import CanonicalProduct


def validate_canonical_product(payload: CanonicalProduct | dict) -> CanonicalProduct:
    """Validate canonical data and return a typed model."""
    if isinstance(payload, CanonicalProduct):
        return CanonicalProduct.model_validate(payload.model_dump())
    return CanonicalProduct.model_validate(payload)


def validation_error_message(error: Exception) -> str:
    if isinstance(error, ValidationError):
        return "; ".join(
            f"{'.'.join(str(part) for part in item['loc'])}: {item['msg']}"
            for item in error.errors()
        )
    return str(error)
