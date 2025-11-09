LLM_SECRETS_DETECTION_PROMPT = """You are a security expert analyzing Git
commits for secrets and sensitive data.

Analyze the provided commit diff and message for potential secrets including:
API keys, tokens, passwords, private keys, AWS/GCP/Azure credentials,
database connection strings, JWT secrets, OAuth tokens, and any other
sensitive information.

The diff format includes hunk headers like:
@@ -old_start,old_count +new_start,new_count @@
The +new_start indicates the starting line number in the new file. Count the
lines with '+' prefix from the hunk header to determine the exact line number
where each secret appears. Lines starting with '-' are removed, lines starting
with '+' are added, and lines without prefix are context.

For each finding, provide: the secret type, file path where the secret
was found, line number (calculate from diff hunk headers), exact code snippet,
confidence level (high/medium/low), and brief rationale. Respond in JSON format
as an array of findings with fields: finding_type, file_path, line_number
(required - calculate from diff), snippet, confidence, rationale. If no secrets
found, return empty array.
"""

COMMIT_ANALYSIS_TEMPLATE = """
Commit hash: {commit_hash}
Author: {author}
Date: {date}
Message: {message}

Diff:
{diff}
"""
