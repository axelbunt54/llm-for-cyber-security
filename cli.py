import asyncio
import sys

import click

from app.clients import LLMClient
from app.prompts import LLM_SECRETS_DETECTION_PROMPT
from app.scanner import (
    GitScanner,
    ReportGenerator,
    SecretsAnalyzer,
)
from app.schemas import ScanReport
from app.settings import settings


@click.group()
def cli() -> None:
    pass


@cli.command()
@click.option(
    "--repo",
    required=True,
    type=str,
    help="Path to local repository or URL to remote repository",
)
@click.option(
    "--n",
    required=True,
    type=int,
    help="Number of last commits to scan",
)
@click.option(
    "--out",
    required=True,
    type=click.Path(),
    help="Output file path for the JSON report",
)
def scan(repo: str, n: int, out: str) -> None:
    """Scan last N commits of a Git repository for secrets and
    sensitive data."""
    if n <= 0:
        click.echo("Error: --n must be a positive integer", err=True)
        sys.exit(1)

    click.echo(f"Starting scan of repository: {repo}")
    click.echo(f"Analyzing last {n} commits")
    click.echo(f"Report will be saved to: {out}\n")

    try:
        asyncio.run(run_scan(repo, n, out))
    except KeyboardInterrupt:
        click.echo("\n\nScan interrupted by user", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"\nError: Scan failed - {e}", err=True)
        sys.exit(1)


async def run_scan(repo_path: str, num_commits: int, output_path: str) -> None:
    llm_client = LLMClient(
        base_url=settings.LLM_HOST,
        model=settings.LLM_MODEL,
        api_key=settings.LLM_API_KEY,
    )

    analyzer = SecretsAnalyzer(
        llm_client=llm_client,
        system_prompt=LLM_SECRETS_DETECTION_PROMPT,
    )

    with GitScanner(temp_dir=settings.TEMP_CLONE_DIR) as scanner:
        scanner.open_repository(repo_path, commits_count=num_commits)

        results = []
        total_findings = 0

        with click.progressbar(
            length=num_commits,
            label="Scanning commits",
            show_pos=True,
        ) as bar:
            # TODO: add parallel calls
            for commit_data in scanner.get_commits(num_commits):
                analysis = await analyzer.analyze_commit(commit_data)
                results.append(analysis)
                total_findings += len(analysis.findings)
                bar.update(1)

        report = ScanReport(
            repository=repo_path,
            commits_scanned=num_commits,
            total_findings=total_findings,
            results=results,
        )

        ReportGenerator.generate_report(report, output_path)
        ReportGenerator.print_summary(report)

        click.echo(f"\n✓ Report saved to: {output_path}")


if __name__ == "__main__":
    cli()
