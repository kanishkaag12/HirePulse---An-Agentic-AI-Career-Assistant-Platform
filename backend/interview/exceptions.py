from fastapi import HTTPException, status


class InterviewError(HTTPException):
    def __init__(self, detail: str, code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=code, detail=detail)


def session_not_found(session_id: str) -> InterviewError:
    return InterviewError(f"Interview session '{session_id}' was not found", status.HTTP_404_NOT_FOUND)
