# CloudCode AI

[![CloudCode CI](https://github.com/Alamgir00/cloudcode-ai-serverless/actions/workflows/ci.yml/badge.svg)](https://github.com/Alamgir00/cloudcode-ai-serverless/actions/workflows/ci.yml)

### Resilient Multi-Provider Serverless AI Code Generation

An AI-powered code generation platform combining serverless
cloud architecture, configurable LLM providers, infrastructure
validation, automated testing and DevSecOps practices.

## Architecture

```mermaid
flowchart TD
    A[Authenticated Client] --> B[Amazon API Gateway]
    B --> C[AWS Lambda]
    C --> D[Provider Manager]
    D --> E[Gemini - Primary]
    D -. Configured fallback .-> F[OpenAI]
    D -. Optional adapter .-> G[Amazon Bedrock]
    E --> H[Generated Code]
    F --> H
    G --> H
    H --> I[Amazon S3]
    C --> J[Amazon CloudWatch]
```

## Implemented Features

- AWS Lambda serverless application
- IAM-authenticated API Gateway HTTP API
- Gemini code generation
- Configurable OpenAI fallback
- Optional Amazon Bedrock provider adapter
- Shared inference deadline budget
- Python syntax validation
- Unique S3 artifact naming
- AES256 server-side encryption
- CloudWatch operational logging
- Environment-based configuration
- Automated unit tests
- Gitleaks secret scanning
- AWS and Azure Terraform validation
- GitHub Actions continuous integration configuration

## Verified Cloud Results

| Metric | Result |
|---|---|
| Live cloud requests | 2 of 2 successful |
| Average Lambda duration | 2.51 seconds |
| First invocation | 4040.36 ms |
| Second invocation | 987.40 ms |
| Initialization duration | 306.03 ms |
| Peak memory usage | 100 MB |
| Allocated memory | 128 MB |
| Deployment package | 3274 bytes |
| Generated S3 artifacts | 2 |
| Active AI provider | Gemini |
| Initial automated tests | 5 passed |

These measurements represent two successful requests,
not a formal load or performance benchmark.

## Project Structure

```text
cloudcode-ai-serverless/
  .github/workflows/
  docs/
  providers/
  scripts/
  terraform/
    aws/
    azure/
  tests/
  config.py
  lambda_function.py
  requirements.txt
  .env.example
  README.md
```

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
chmod 600 .env
```

Configure the required environment variables in the private
.env file. Never commit API keys or cloud credentials.

## Automated Testing

```bash
python -m unittest discover -s tests -v
```

## Terraform Validation

```bash
terraform -chdir=terraform/aws init -backend=false
terraform -chdir=terraform/aws validate

terraform -chdir=terraform/azure init -backend=false
terraform -chdir=terraform/azure validate
```

AWS Terraform currently discovers existing infrastructure.
Azure Terraform defines an optional storage foundation.

## Deployment

Configure an existing Lambda function, S3 bucket and
IAM-authenticated API Gateway before running:

```bash
python scripts/deploy.py
```

Deployment requires explicit approval and can incur cloud
and model inference charges.

## Security

- Credentials excluded from Git
- Environment-specific deployment configuration
- AWS account verification before deployment
- IAM-authenticated API access
- Encrypted S3 artifacts
- Secret scanning before publication
- Generated code is not automatically executed

## Current Limitations and Roadmap

- Live Gemini inference is verified.
- OpenAI inference was verified locally.
- Cloud fallback is configured and mock-tested,
  but live fallback has not been verified.
- Native Bedrock inference is blocked by account access.
- AWS Terraform is read-only infrastructure discovery.
- Azure application deployment remains planned.
- GitHub Actions provides CI configuration, not automated CD.
- Expanded regression testing, least-privilege IAM,
  managed secrets and load testing remain planned.

## Author

**Sk Alamgir Ali**

DevOps | SRE | Cloud Engineering | AI Engineering
