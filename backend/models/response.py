from dataclasses import dataclass
from typing import Optional


@dataclass
class ResponseModel:
    status: str = "ok"
    message: str = ""
    data: Optional[dict] = None
