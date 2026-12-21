from enum import Enum
from typing import Any

from fastapi import HTTPException, status


class ErrorResponses(Enum):
    """
    Enum class for error responses used in the API.
    (status_code, description) tuples are used to define the error responses.
    """
    # List of error responses:
    # ******
    DATABASE_UNAVAILABLE = (status.HTTP_503_SERVICE_UNAVAILABLE, "Database is not available!")
    # ******

    def __init__(self, status_code: int, description: str) -> None:
        self.status_code: int = status_code
        self.description: str = description

    def __call__(self) -> HTTPException:
        """
        Creates an HTTPException instance with the status code and description of the error response.
        Use example: raise ErrorResponses.DATABASE_UNAVAILABLE() [from exception]

        Returns:
            HTTPException: An instance of HTTPException with the status code and description of the error response.
        """
        return HTTPException(status_code=self.status_code, detail=self.description)

    def response(self) -> dict[int, dict[str, Any]]:
        """
        Creates a response dictionary for the FastAPI responses route decorator.
        Use example: responses={**ErrorResponses.DATABASE_UNAVAILABLE.response(),}
        """
        response: dict[int, dict[str, Any]] = {
            self.status_code: {
                "description": self.description
            }
        }
        return response
