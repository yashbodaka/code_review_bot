# 🤖 AI Code Review Bot

An automated code review bot powered by **Google Gemini** that integrates with GitHub Pull Requests to detect security vulnerabilities, bugs, and best practice violations.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)
![LangChain](https://img.shields.io/badge/LangChain-1.2+-orange.svg)

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Quick Start](#-quick-start)
- [Configuration](#-configuration)
- [API Endpoints](#-api-endpoints)
- [Testing](#-testing)
- [Supported Languages](#-supported-languages)
- [Detection Capabilities](#-detection-capabilities)
- [Project Structure](#-project-structure)
- [Contributing](#-contributing)

## ✨ Features

- 🔒 **Security Detection**: Hardcoded secrets, SQL injection, XSS vulnerabilities
- 🐛 **Bug Finding**: Null pointers, uncaught exceptions, resource leaks, off-by-one errors
- ⚡ **Performance Issues**: Inefficient loops, N+1 queries, memory problems
- ✅ **Best Practices**: Missing validation, error handling, code quality suggestions
- 🔄 **Real-time Reviews**: Automatically triggered on PR open, update, or reopen
- 📊 **Structured Output**: Clear markdown reports with severity levels and line numbers

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   GitHub PR     │────▶│   FastAPI       │────▶│   LangChain     │
│   (Webhook)     │     │   Server        │     │   + Gemini      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                │                        │
                                ▼                        ▼
                        ┌─────────────────┐     ┌─────────────────┐
                        │   GitHub API    │◀────│   JSON Parser   │
                        │   (Comments)    │     │   (Structured)  │
                        └─────────────────┘     └─────────────────┘
```

**Flow:**
1. Developer pushes code to a Pull Request
2. GitHub sends webhook to FastAPI server
3. Server fetches changed files via GitHub API
4. LangChain sends code to Gemini for analysis
5. Results are parsed and posted as PR comment

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- [Pipenv](https://pipenv.pypa.io/) (recommended) or pip
- Google Gemini API Key
- GitHub Personal Access Token

### 1. Clone and Install

```bash
git clone https://github.com/yourusername/code_review_bot.git
cd code_review_bot

# Using Pipenv (recommended)
pipenv install
pipenv shell

# Or using pip
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Google Gemini API Key (https://aistudio.google.com/app/apikey)
GOOGLE_API_KEY=your_gemini_api_key

# GitHub Personal Access Token (repo scope required)
GITHUB_TOKEN=your_github_token

# Webhook Secret (any random string)
GITHUB_WEBHOOK_SECRET=your_secret_here
```

### 3. Run the Server

```bash
# With Pipenv
pipenv run uvicorn app.main:app --reload --port 8000

# Or directly
uvicorn app.main:app --reload --port 8000
```

### 4. Expose for Webhooks (Development)

For local development, use a tunneling service:

```bash
# Using localtunnel
npx localtunnel --port 8000

# Or ngrok
ngrok http 8000
```

### 5. Configure GitHub Webhook

1. Go to your repository → **Settings** → **Webhooks** → **Add webhook**
2. Set the following:
   - **Payload URL**: `https://your-tunnel-url/webhook`
   - **Content type**: `application/json`
   - **Secret**: Same as `GITHUB_WEBHOOK_SECRET` in `.env`
   - **Events**: Select **Pull requests**

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GOOGLE_API_KEY` | Google Gemini API key | ✅ |
| `GITHUB_TOKEN` | GitHub PAT with repo access | ✅ |
| `GITHUB_WEBHOOK_SECRET` | Webhook signature secret | ✅ |

### Application Settings

Edit `app/config.py` to customize:

```python
class Settings:
    MODEL_NAME: str = "gemini-2.5-flash"  # LLM model
    MAX_TOKENS: int = 8192                 # Response limit
    TEMPERATURE: float = 0.1               # Creativity (lower = precise)
    MAX_FILE_SIZE: int = 50000             # Skip files > 50KB
```

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/health` | GET | Detailed status with config check |
| `/webhook` | POST | GitHub webhook handler |
| `/review/{owner}/{repo}/{pr}` | POST | Manual review trigger |

### Manual Review Example

```bash
curl -X POST http://localhost:8000/review/owner/repo/123
```

## 🧪 Testing

### Run the Test Suite

The bot includes a comprehensive test suite to validate detection accuracy:

```bash
cd code_review_bot
pipenv run python tests/run_tests.py
```

### Test Categories

| Category | Tests | Description |
|----------|-------|-------------|
| Security | 6 | Hardcoded secrets, SQL injection, etc. |
| Performance | 4 | N+1 queries, inefficient loops |
| Bug Patterns | 7 | Null checks, error handling, leaks |
| Good Code | 3 | False positive validation |

### Sample Output

```
============================================================
TEST SUMMARY
============================================================
Total Tests: 20
Passed: 20
Failed: 0
Accuracy: 100.0%
```

## 💻 Supported Languages

| Language | Extensions |
|----------|------------|
| Python | `.py` |
| JavaScript | `.js`, `.jsx` |
| TypeScript | `.ts`, `.tsx` |
| Java | `.java` |
| Go | `.go` |
| Rust | `.rs` |
| C/C++ | `.c`, `.cpp` |
| C# | `.cs` |
| Ruby | `.rb` |
| PHP | `.php` |
| Swift | `.swift` |
| Kotlin | `.kt` |

## 🎯 Detection Capabilities

### ✅ Reliably Detects

- Hardcoded API keys, passwords, and secrets
- SQL injection (string concatenation and formatting)
- Insecure deserialization (pickle)
- Missing error handling
- Resource leaks (unclosed files)
- Off-by-one errors
- N+1 query patterns

### ⚠️ Sometimes Detects

- Complex logic bugs
- Race conditions
- Architecture violations
- Performance bottlenecks in context

### ❌ Limitations

- Cannot compile or run code
- May have false positives on clean code
- Not a replacement for human review
- Requires internet connectivity

## 📁 Project Structure

```
code_review_bot/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── config.py             # Configuration and settings
│   ├── main.py               # FastAPI application
│   ├── models.py             # Pydantic data models
│   ├── review_chain.py       # LangChain + Gemini logic
│   └── github_client.py      # GitHub API integration
├── tests/
│   ├── __init__.py
│   ├── run_tests.py          # Test runner
│   ├── security_issues.py    # Security test cases
│   ├── performance_issues.py # Performance test cases
│   ├── bug_patterns.py       # Bug pattern test cases
│   └── good_code.py          # False positive tests
├── .env.example              # Environment template
├── Pipfile                   # Pipenv dependencies
├── requirements.txt          # Pip dependencies
└── README.md                 # This file
```

## 🔧 Troubleshooting

### Common Issues

**Webhook not receiving events:**
- Verify the tunnel URL is accessible
- Check GitHub webhook delivery logs
- Ensure the secret matches exactly

**No issues detected:**
- Verify `GOOGLE_API_KEY` is valid
- Check server logs for API errors
- Ensure file extensions are supported

**Import errors:**
- Run from project root directory
- Ensure virtual environment is activated
- Check `PYTHONPATH` includes project root

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing`)
5. Open a Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

**Built with ❤️ using FastAPI, LangChain, and Google Gemini**
