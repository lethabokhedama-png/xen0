# Xen0 (X0) 🔓

> A unified penetration testing framework that orchestrates industry-standard security tools under a single CLI and Web UI.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-teal.svg)](https://fastapi.tiangolo.com)
[![React + Vite](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61dafb.svg)](https://vitejs.dev)

---

## What is Xen0?

Xen0 (X0) is a modular penetration testing platform that wraps and orchestrates tools like **nmap**, **sqlmap**, **ffuf**, **nikto**, **nuclei**, **gobuster**, and **Metasploit** under one roof. Run scans from the terminal using the `x0` CLI or launch the web dashboard for a clean visual interface — both backed by the same FastAPI engine.

**Built for:** Security engineers running pre-deployment audits on web apps, APIs, and network infrastructure.

---

## Features

- **Unified CLI** — `x0 scan`, `x0 report`, `x0 tools` via Typer + Rich
- **Web Dashboard** — React + Vite frontend with real-time scan streaming
- **FastAPI Backend** — RESTful API + WebSocket live output
- **7 Tool Integrations** — nmap, sqlmap, ffuf, nikto, nuclei, gobuster, metasploit
- **Structured Reports** — JSON and HTML export for every scan
- **Job Management** — Run, cancel, and track multiple concurrent scans
- **Docker Ready** — One `docker-compose up` to run everything

---

## Stack

| Layer | Technology |
|---|---|
| CLI | Python + Typer + Rich |
| Backend | FastAPI + Uvicorn |
| Frontend | React + Vite + TailwindCSS |
| Database | SQLite via SQLAlchemy |
| Package Manager | uv |
| Containers | Docker + Docker Compose |

---

## Project Structure

```
xen0/
├── core/                   # Orchestration engine + tool wrappers
│   ├── engine.py           # Job runner with async subprocess streaming
│   ├── reporter.py         # JSON + HTML report generation
│   ├── tools/              # One wrapper per integrated tool
│   └── parsers/            # Standalone output parsers
├── api/                    # FastAPI backend
│   ├── main.py
│   ├── models.py
│   └── routes/
├── cli/                    # Typer CLI (x0 / xen0 commands)
│   └── commands/
├── web/                    # React + Vite frontend
│   └── src/
├── data/                   # Reports and logs (gitignored)
├── docker-compose.yml
└── pyproject.toml
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv)
- Node.js 18+ (for web frontend)
- Docker + Docker Compose (optional)

### Install (Local)

```bash
git clone https://github.com/lethabokhedama-png/xen0.git
cd xen0

# Install Python deps
uv sync

# Run the API
uv run uvicorn api.main:app --reload --port 8000

# In another terminal — run the CLI
uv run x0 --help

# In another terminal — run the web UI
cd web && npm install && npm run dev
```

### Install (Docker)

```bash
git clone https://github.com/lethabokhedama-png/xen0.git
cd xen0
docker-compose up --build
```

- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Web UI: http://localhost:5173

---

## CLI Usage

```bash
# List all available tools
x0 tools list

# Run an nmap scan
x0 scan run --tool nmap --target 192.168.1.1 --profile service

# Run a nuclei scan
x0 scan run --tool nuclei --target https://example.com --severity high,critical

# Run an ffuf directory fuzz
x0 scan run --tool ffuf --target https://example.com --mode dir

# List all jobs
x0 scan list

# View a job's results
x0 scan status <job-id>

# Generate a report
x0 report generate <job-id> --format html
```

---

## API Reference

FastAPI auto-docs available at `http://localhost:8000/docs`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/tools` | List all available tools |
| POST | `/scans` | Create and start a new scan job |
| GET | `/scans` | List all scan jobs |
| GET | `/scans/{id}` | Get job details and results |
| DELETE | `/scans/{id}` | Cancel a running job |
| GET | `/scans/{id}/stream` | WebSocket real-time output stream |
| GET | `/reports/{id}` | Download scan report |

---

## Integrated Tools

| Tool | Category | Purpose |
|---|---|---|
| nmap | Network | Port scanning, service detection, OS fingerprinting |
| sqlmap | Web | SQL injection detection and exploitation |
| ffuf | Web | Directory and parameter fuzzing |
| nikto | Web | Web server vulnerability scanning |
| nuclei | Web | Template-based vulnerability scanning |
| gobuster | Recon | Directory, DNS, and vhost brute-forcing |
| metasploit | Exploit | Module execution, auxiliary scanning, payloads |

---

## ⚠️ Legal Notice

Xen0 is designed for **authorized security testing only**. Only use this tool against systems you own or have explicit written permission to test. Unauthorized use is illegal and unethical. The author assumes no liability for misuse.

---

## Contributing

PRs welcome. Please open an issue first for major changes.

1. Fork the repo
2. Create a feature branch (`git checkout -b feat/new-tool`)
3. Commit your changes
4. Push and open a PR

---

## Author

**lethabokhedama-png** — [github.com/lethabokhedama-png](https://github.com/lethabokhedama-png)

---

## License

[MIT](LICENSE) © 2025 lethabokhedama-png