from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field


class ConfidenceLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class FindingType(str, Enum):
    API_KEY = "API_KEY"
    TOKEN = "TOKEN"
    PASSWORD = "PASSWORD"
    PRIVATE_KEY = "PRIVATE_KEY"
    CREDENTIAL = "CREDENTIAL"
    DATABASE_CONNECTION = "DATABASE_CONNECTION"
    JWT_SECRET = "JWT_SECRET"
    OAUTH_TOKEN = "OAUTH_TOKEN"
    OTHER = "OTHER"


class Finding(BaseModel):
    finding_type: FindingType
    file_path: Annotated[
        str, Field(description="Path to the file where the secret was found")
    ]
    line_number: Annotated[
        int | None,
        Field(
            default=None,
            description=(
                "Line number where the secret was found (if available)"
            ),
        ),
    ]
    snippet: Annotated[
        str, Field(description="Code snippet containing the secret")
    ]
    confidence: ConfidenceLevel
    rationale: Annotated[str, Field(description="Explanation for the finding")]


class CommitAnalysis(BaseModel):
    commit_hash: Annotated[str, Field(description="SHA hash of the commit")]
    commit_message: Annotated[str, Field(description="Commit message")]
    author: Annotated[str, Field(description="Commit author")]
    date: Annotated[str, Field(description="Commit date")]
    findings: list[Finding] = Field(default_factory=list)
