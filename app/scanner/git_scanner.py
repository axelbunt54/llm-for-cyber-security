import os
import shutil
import tempfile
from typing import Generator

from git import Commit, Repo
from loguru import logger


class CommitData:
    def __init__(
        self,
        commit_hash: str,
        message: str,
        author: str,
        date: str,
        diff: str,
    ) -> None:
        self.commit_hash = commit_hash
        self.message = message
        self.author = author
        self.date = date
        self.diff = diff


class GitScanner:
    def __init__(self, temp_dir: str) -> None:
        self.temp_dir = temp_dir
        self.repo: Repo | None = None
        self.cloned_path: str | None = None
        self.commits_depth: int | None = None

    def open_repository(self, repo_path: str, commits_count: int = 50) -> None:
        self.commits_depth = commits_count
        # TODO: check for unsafe repository URL, e.g. file://, etc.
        if repo_path.startswith(("https://", "git@")):
            logger.info(f"Cloning remote repository: {repo_path}")
            self._clone_remote_repo(repo_path)
        else:
            logger.info(f"Opening local repository: {repo_path}")
            self._open_local_repo(repo_path)

    def _clone_remote_repo(self, url: str) -> None:
        os.makedirs(self.temp_dir, exist_ok=True)
        temp_path = tempfile.mkdtemp(dir=self.temp_dir)
        self.cloned_path = temp_path

        depth = (self.commits_depth) + 1 if self.commits_depth else None

        try:
            self.repo = Repo.clone_from(url, temp_path, depth=depth)
            logger.info(f"Successfully cloned repository to {temp_path}")
        except Exception as e:
            logger.error(f"Failed to clone repository: {e}")
            self._cleanup()
            raise

    def _open_local_repo(self, path: str) -> None:
        try:
            self.repo = Repo(path)
            logger.info(f"Successfully opened local repository: {path}")
        except Exception as e:
            logger.error(f"Failed to open local repository: {e}")
            raise

    def get_commits(self, n: int) -> Generator[CommitData, None, None]:
        if not self.repo:
            raise ValueError("Repository not opened")

        logger.info(f"Fetching last {n} commits")
        commits = list(self.repo.iter_commits(max_count=n))

        for commit in commits:
            yield self._extract_commit_data(commit)

    def _extract_commit_data(self, commit: Commit) -> CommitData:
        diff_text = self._get_commit_diff(commit)

        return CommitData(
            commit_hash=commit.hexsha,
            message=commit.message.strip(),
            author=str(commit.author),
            date=commit.authored_datetime.isoformat(),
            diff=diff_text,
        )

    def _get_commit_diff(self, commit: Commit) -> str:
        if not commit.parents:
            diff = commit.diff(None, create_patch=True)
        else:
            diff = commit.diff(commit.parents[0], create_patch=True)

        diff_text_parts = []
        for diff_item in diff:
            if diff_item.diff:
                diff_text_parts.append(
                    diff_item.diff.decode("utf-8", errors="ignore")
                )

        return "\n".join(diff_text_parts)

    def _cleanup(self) -> None:
        if self.cloned_path and os.path.exists(self.cloned_path):
            try:
                shutil.rmtree(self.cloned_path)
                logger.info(
                    f"Cleaned up temporary directory: {self.cloned_path}"
                )
            except Exception as e:
                logger.warning(f"Failed to cleanup temporary directory: {e}")

    def close(self) -> None:
        if self.repo:
            self.repo.close()
        self._cleanup()

    def __enter__(self) -> "GitScanner":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
