from fastapi import HTTPException, status


def raise_forbidden(detail: str = "Insufficient role") -> None:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
