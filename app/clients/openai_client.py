import instructor
from loguru import logger
from openai import AsyncOpenAI, InternalServerError, RateLimitError
from openai.types.chat import ChatCompletionMessageParam
from pydantic import SecretStr
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.schemas import CommitAnalysis


class SafeLogger:
    """Safe logger workaround that escapes curly braces to prevent loguru
    formatting issues with tenacity.

    More info:
    https://github.com/Delgan/loguru/issues/1008
    https://loguru.readthedocs.io/en/stable/resources/troubleshooting.html#why-logging-a-message-with-f-string-sometimes-raises-an-exception
    """

    def __init__(self, logger_instance: "logger.Logger") -> None:
        self.logger = logger_instance

    def log(self, level: str, message: str, *args, **kwargs) -> None:
        safe_message = message.replace("{", "{{").replace("}", "}}")
        return self.logger.log(level, safe_message, *args, **kwargs)


_safe_logger = SafeLogger(logger)


class LLMClientError(Exception):
    pass


class LLMClient:
    def __init__(self, base_url: str, model: str, api_key: SecretStr) -> None:
        self._openai_client = AsyncOpenAI(
            base_url=base_url, api_key=api_key.get_secret_value()
        )
        self._client = instructor.from_openai(self._openai_client)
        self.model = model

    @retry(
        retry=retry_if_exception_type(RateLimitError)
        | retry_if_exception_type(InternalServerError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=22.5, min=4, max=45),
        before_sleep=before_sleep_log(_safe_logger, "WARNING"),
        reraise=True,
    )
    async def request_commit_completion(
        self, messages: list[ChatCompletionMessageParam]
    ) -> CommitAnalysis:
        return await self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            response_model=CommitAnalysis,
            max_retries=3,
        )
