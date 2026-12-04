from pydantic import BaseModel


class StackFrame(BaseModel):
    file: str
    line: int
    function: str
    code: str | None = None


class ParsedTrace(BaseModel):
    error_type: str
    message: str
    frames: list[StackFrame]
