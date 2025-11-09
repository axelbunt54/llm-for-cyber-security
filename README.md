# LLM Git Scanner

[![Python](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://github.com/pre-commit/pre-commit)

An LLM-powered CLI tool that scans Git repository commits for secrets and sensitive data by analyzing diffs and commit messages.


## 📖 Original Task
> Build an LLM-powered tool that scans the last N commits of a Git repository for secrets or other sensitive data by analyzing diffs and commit messages.
> 
> You may use any LLM of your choice (e.g., a local model like Llama or a hosted API) and may optionally combine it with simple heuristics (regex/entropy) to reduce false positives.
> 
> Provide a minimal CLI (e.g., `scan --repo <path|url> --n <commits> --out report.json`) to run the analysis.
> 
> Output a single JSON report with enough detail to later locate and review each issue—at minimum: commit hash, file path, line/offset or snippet, finding type, and a brief rationale/confidence.
> 
> Include a short README with setup steps and an example command.


## 🚀 Quick Start Guide (Docker - No Installation Required)

### Prerequisites
- Docker installed

```shell
# 1. Clone and navigate to the project
git clone https://github.com/axelbunt54/llm-for-cyber-security.git
cd llm-for-cyber-security

# 2. Configure environment variables
# The tool is LLM-agnostic and works with any OpenAI-compatible API
# (OpenAI, Ollama, LocalAI, etc.). Copy the example env file and configure
# your LLM settings (LLM_HOST, LLM_MODEL, LLM_API_KEY)
cp .env.example .env

# 3. Build the image
docker build -t git-scanner .

# 4. Scan remote repository (reports saved to ./reports/ on host)
docker run --rm \
  -v ${pwd}/reports:/home/app/reports \
  --env-file .env \
  git-scanner \
  scan --repo <url> --n <commits> --out reports/report.json

# 5. Or scan local repository (mount your repo as read-only)
docker run --rm \
  -v /path/to/your/repo:/repo:ro \
  -v ${pwd}/reports:/home/app/reports \
  --env-file .env \
  git-scanner \
  scan --repo /repo --n <commits> --out reports/report.json
```

### Parameters

- `--repo`: Path to local repository or URL to remote repository (required)
- `--n`: Number of last commits to scan (required, must be positive)
- `--out`: Output file path for JSON report (required)

### Troubleshooting

**macOS Docker Desktop File Sharing Issues:** If Docker Desktop doesn't save File Sharing settings and/or shows "mounts denied" error:
- Use `/tmp` directory to save reports (always available): `-v /tmp/reports:/home/app/reports`. Then `cp`.

## 📄 Report Format

The tool generates a JSON report with the following structure:

```json
{
  "repository": "/path/to/repo",
  "commits_scanned": 10,
  "total_findings": 3,
  "results": [
    {
      "commit_hash": "abc123...",
      "commit_message": "Add API integration",
      "author": "John Doe <john@example.com>",
      "date": "2024-01-15T10:30:00",
      "findings": [
        {
          "finding_type": "API_KEY",
          "file_path": "src/config.py",
          "line_number": 42,
          "snippet": "api_key = 'sk-abc123...'",
          "confidence": "high",
          "rationale": "Hardcoded API key in source code"
        }
      ]
    }
  ]
}
```

### Finding Types

- `API_KEY`: API keys and access tokens
- `TOKEN`: Generic tokens
- `PASSWORD`: Passwords and secrets
- `PRIVATE_KEY`: SSH, PGP, or other private keys
- `CREDENTIAL`: Credentials
- `DATABASE_CONNECTION`: Database connection strings
- `JWT_SECRET`: JWT signing secrets
- `OAUTH_TOKEN`: OAuth tokens
- `OTHER`: Other sensitive data

### 💡 Examples

You can check out two example reports from real GitHub repositories in the [`examples/`](examples/) directory:

- [`report_1.json`](examples/report_1.json)
- [`report_2.json`](examples/report_2.json)

## 🏗️ Architecture

### Component Overview

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI[Command Line Interface<br/>cli.py]
    end

    subgraph "Scanner Layer"
        GS[GitScanner<br/>git_scanner.py]
        SA[SecretsAnalyzer<br/>llm_analyzer.py]
        RG[ReportGenerator<br/>report_generator.py]
    end

    subgraph "Client Layer"
        LC[LLMClient<br/>openai_client.py<br/>Instructor + Tenacity for retries<br/>Structured Output]
        LLM[LLM API<br/>OpenAI/Ollama/etc]
    end

    subgraph "Storage"
        REPO[(Git Repository<br/>Local/Remote)]
        TMP[(Temporary Clone<br/>.tmp_repos/)]
        JSON[report.json<br/>Output Report]
    end

    CLI -->|1. scan command| GS
    GS -->|clone if remote| REPO
    REPO -->|store temp| TMP
    GS -->|2. fetch commits| SA
    SA -->|3. analyze each commit| LC
    LC -->|4. API request| LLM
    LLM -->|5. secrets detection| LC
    LC -->|6. findings| SA
    SA -->|7. analysis results| RG
    RG -->|8. generate JSON| JSON
    RG -->|9. print summary| CLI

    style CLI fill:#e1f5ff,stroke:#01579b,stroke-width:2px,color:#000
    style GS fill:#fff4e1,stroke:#e65100,stroke-width:2px,color:#000
    style SA fill:#fff4e1,stroke:#e65100,stroke-width:2px,color:#000
    style RG fill:#fff4e1,stroke:#e65100,stroke-width:2px,color:#000
    style LC fill:#ff6b9d,stroke:#c2185b,stroke-width:3px,color:#000
    style LLM fill:#ffe1f5,stroke:#c2185b,stroke-width:2px,color:#000
    style REPO fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#000
    style TMP fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#000
    style JSON fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#000
```

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant GitScanner
    participant SecretsAnalyzer
    participant LLMClient
    participant LLM
    participant ReportGenerator

    User->>CLI: scan --repo <url> --n 10 --out report.json
    CLI->>GitScanner: open_repository(url, commits_count=10)
    
    alt Remote Repository
        GitScanner->>GitScanner: clone with depth=11
    else Local Repository
        GitScanner->>GitScanner: open local .git
    end

    CLI->>GitScanner: get_commits(10)
    
    loop For each commit
        GitScanner->>GitScanner: extract diff + metadata
        GitScanner-->>CLI: CommitData
        CLI->>SecretsAnalyzer: analyze_commit(commit_data)
        SecretsAnalyzer->>LLMClient: request_completion(messages)
        LLMClient->>LLM: API call with prompt
        alt Server Error or Invalid Format
            LLM-->>LLMClient: error response
            LLMClient->>LLMClient: tenacity retry<br/>(max 3 attempts)
        end
        LLM-->>LLMClient: Structured Output<br/>(CommitAnalysis)
        LLMClient-->>SecretsAnalyzer: CommitAnalysis
        SecretsAnalyzer-->>CLI: CommitAnalysis
    end

    CLI->>ReportGenerator: generate_report(scan_report)
    ReportGenerator->>ReportGenerator: create JSON structure
    ReportGenerator-->>User: report.json + summary
```

## 🔮 Future Improvements

- **Parallel Processing**: Add parallel calls for analyzing multiple commits simultaneously to improve performance (`cli.py`)
- **URL Validation**: Implement comprehensive URL validation to prevent SSRF attacks when cloning remote repositories (`app/scanner/git_scanner.py`)
- **Large Commit Handling**: Add support for handling very large commits (truncation or chunking strategies)
- **Export Formats**: Support additional export formats (CSV, HTML, Markdown) beyond JSON

## 🛠️ Local Development Setup

**Note:** This section is for developers who want to modify the code.
If you just want to try the app, use Docker Quick Start above.

### Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/getting-started/installation/) package manager
- [just](https://github.com/casey/just) command runner
- [pre-commit](https://pre-commit.com/#install) hooks.

### Local Installation

```bash
# Install dependencies
just install
```

> If you contribute, use `just lint` to keep things nice and clean. 🙃
