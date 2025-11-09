from typing import Annotated

from pydantic import BaseModel, Field

from app.schemas.commit_analysis import CommitAnalysis


class ScanReport(BaseModel):
    repository: Annotated[str, Field(description="Repository path or URL")]
    commits_scanned: Annotated[
        int, Field(description="Number of commits scanned")
    ]
    total_findings: Annotated[
        int, Field(description="Total number of findings")
    ]
    results: list[CommitAnalysis] = Field(default_factory=list)
