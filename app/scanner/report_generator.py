import json
from pathlib import Path

from loguru import logger

from app.schemas import ScanReport


class ReportGenerator:
    @staticmethod
    def generate_report(report: ScanReport, output_path: str) -> None:
        logger.info(f"Generating report to {output_path}")

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        report_dict = report.model_dump(mode="json")

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(report_dict, f, indent=2, ensure_ascii=False)

        logger.info(
            f"Report saved: {report.commits_scanned} commits scanned, "
            f"{report.total_findings} findings"
        )

    @staticmethod
    def print_summary(report: ScanReport) -> None:
        print(f"\n{'=' * 60}")
        print("SCAN SUMMARY")
        print(f"{'=' * 60}")
        print(f"Repository: {report.repository}")
        print(f"Commits scanned: {report.commits_scanned}")
        print(f"Total findings: {report.total_findings}")
        print(f"{'=' * 60}\n")

        if report.total_findings > 0:
            print("Findings by type:")
            findings_by_type: dict[str, int] = {}
            for result in report.results:
                for finding in result.findings:
                    finding_type = finding.finding_type.value
                    findings_by_type[finding_type] = (
                        findings_by_type.get(finding_type, 0) + 1
                    )

            for finding_type, count in sorted(
                findings_by_type.items(), key=lambda x: x[1], reverse=True
            ):
                print(f"  - {finding_type}: {count}")
            print()
