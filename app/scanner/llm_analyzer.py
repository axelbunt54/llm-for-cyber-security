from loguru import logger
from openai.types.chat import (
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam,
)

from app.clients.openai_client import LLMClient
from app.prompts import COMMIT_ANALYSIS_TEMPLATE
from app.scanner.git_scanner import CommitData
from app.schemas import CommitAnalysis


class SecretsAnalyzer:
    def __init__(self, llm_client: LLMClient, system_prompt: str) -> None:
        self.llm_client = llm_client
        self.system_prompt = system_prompt

    async def analyze_commit(self, commit_data: CommitData) -> CommitAnalysis:
        logger.info(f"Analyzing commit {commit_data.commit_hash[:8]}")

        user_message = self._format_commit_for_analysis(commit_data)

        system_prompt_msg = ChatCompletionSystemMessageParam(
            role="system", content=self.system_prompt
        )
        user_prompt_msg = ChatCompletionUserMessageParam(
            role="user", content=user_message
        )

        try:
            analysis = await self.llm_client.request_commit_completion(
                messages=[system_prompt_msg, user_prompt_msg]
            )

            analysis.commit_hash = commit_data.commit_hash
            analysis.commit_message = commit_data.message
            analysis.author = commit_data.author
            analysis.date = commit_data.date

            logger.info(
                f"Found {len(analysis.findings)} potential secrets in commit "
                f"{commit_data.commit_hash[:8]}"
            )

            return analysis

        except Exception as e:
            logger.error(
                f"Error analyzing commit {commit_data.commit_hash[:8]}: {e}"
            )
            return self._create_empty_analysis(commit_data)

    def _format_commit_for_analysis(self, commit_data: CommitData) -> str:
        return COMMIT_ANALYSIS_TEMPLATE.format(
            commit_hash=commit_data.commit_hash,
            author=commit_data.author,
            date=commit_data.date,
            message=commit_data.message,
            diff=commit_data.diff,
        )

    def _create_empty_analysis(
        self, commit_data: CommitData
    ) -> CommitAnalysis:
        return CommitAnalysis(
            commit_hash=commit_data.commit_hash,
            commit_message=commit_data.message,
            author=commit_data.author,
            date=commit_data.date,
            findings=[],
        )
