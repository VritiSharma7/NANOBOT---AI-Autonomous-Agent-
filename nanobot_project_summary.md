Nanobot Project — Detailed Summary
=================================

1) Project Overview
- Purpose: Nanobot is a modular, extensible agent/chatbot platform that connects LLM-based agents to real-world messaging channels (WhatsApp, Telegram, Slack, Discord, etc.), provides a developer-friendly CLI and Control UI, supports scheduled automation (cron/heartbeat), and allows mixing local and remote LLM providers (e.g., Ollama, OpenAI).
- Primary capabilities: multi-channel I/O, session and state management, tool-enabled agent loop (LLM orchestration), bridge adapters for protocol-specific clients, plugin/skills architecture, and a lightweight web-based control interface.

2) Technologies & Frameworks
- Language: Python 3.11 (core service and agent runtime)
- CLI: `Typer` (declarative CLI in `nanobot.cli.commands`)
- Async & Realtime: `asyncio` + `websockets` (Control UI, bridge comms, channel workers)
- Logging: `loguru` for structured logs
- Configuration and models: Pydantic-based schemas in `nanobot/config/schema.py`
- Channels: Python modules under `nanobot/channels/` (Telegram, WhatsApp, etc.)
- Bridges: Node.js + TypeScript project in `bridge/` (WhatsApp bridge uses `@whiskeysockets/baileys`)
- Local LLMs: `ollama/` integration supports running private models locally
- Containerization: `Dockerfile` and `docker-compose.yml` for reproducible deployment
- Tests: simple pytest tests in `tests/`

3) Architecture & Component Integration
- Agent Loop: `nanobot.agent.loop` — coordinates reasoning, tool usage and iterative prompting against a configured provider (LiteLLM/OpenAI/custom/Ollama).
- Message Bus: `nanobot.bus.queue` — internal inbound/outbound queues and dispatch.
- Channel Manager: `nanobot.channels.manager` — spins up per-channel tasks that connect to external services or bridges.
- Bridges: external processes (Node bridge) that interact with protocol-specific libs and expose a WebSocket interface to Python channels.
- Control UI: `nanobot/web/control_ui.py` — HTTP server + WebSocket to monitor, interact and send messages through the agent.
- Persistence & Config: runtime config in `~/.nanobot/config.json` and persisted auth/bridge directories under `~/.nanobot`.

Architecture diagram (Mermaid, also included in PDF as a simple rendered image):

```mermaid
flowchart LR
	A[WhatsApp / Telegram] -->|protocol| B[Bridge (Node.js for WA)]
	B -->|ws| C[WhatsAppChannel (Python)]
	D[Control UI] -->|ws| C
	C --> E[Message Bus]
	E --> F[Agent Loop]
	F -->|outbound| E
	E -->|send| B
```

4) WhatsApp Integration Flow (practical)
- The Node bridge (in `bridge/`) handles WhatsApp Web via Baileys and exposes a local WebSocket server (default `ws://localhost:3001`).
- `python` starts the `WhatsAppChannel` which connects to that WebSocket and exchanges JSON messages (auth, message, status, qr).
- CLI helpers automate copying the bridge to `~/.nanobot/bridge`, `npm install`, and `npm run build` before starting it.

5) Docker & Ollama
- Docker: Use `docker-compose.yml` or `Dockerfile` for containerized runs. Typical pattern: run backend Python service in one container and optional Node bridge in another or on the host.
	- Example quick command:

```bash
docker-compose up --build
```

- Ollama: run an Ollama server locally (outside repo) and configure `providers` in `~/.nanobot/config.json` to point to the local Ollama endpoint and model name. This enables private on-prem inference.

6) SDLC — From Basic to Advanced (summary of models and when to use them)

- Waterfall (basic): linear phases — requirements → design → implementation → testing → deployment → maintenance. Good for small, well-defined projects. Less flexible for frequent changes.

- Agile (recommended for this project): iterative sprints, continuous feedback, frequent releases, close stakeholder involvement. Ideal for evolving platforms where channels/providers change often.

- DevOps (CI/CD): integrate automated testing, linting, builds, and deployment pipelines. Use Docker images, run integration tests for bridges, and automate deployments to staging/production.

- CI/CD + GitOps (advanced): declarative infra (Terraform/Bicep), Kubernetes + Helm for orchestration, GitOps for automated deployments, monitoring, and canary rollouts.

- MLOps (for model lifecycle): model versioning, evaluation, rollback, drift detection, private model hosting (Ollama), and Canary evaluation for model updates.

SDLC diagram (flow):

```mermaid
sequenceDiagram
	participant PM as Product
	participant Dev as Dev Team
	participant CI as CI/CD
	participant Prod as Production
	PM->>Dev: Define features
	Dev->>CI: Push PR
	CI->>Dev: Run tests/build
	CI->>Prod: Deploy (if green)
```

7) Developer Run / Setup Steps (copyable)

Windows PowerShell examples:

```powershell
python -m venv venv311
.\\venv311\\Scripts\\Activate.ps1
pip install -r requirements.txt
# Build & start bridge (if using local bridge)
cd bridge
npm install
npm run build
# In project root: start gateway
.\\venv311\\Scripts\\python.exe -m nanobot.cli.commands gateway --verbose
# Link WhatsApp (scan QR)
.\\venv311\\Scripts\\python.exe -m nanobot.cli.commands channels login
```

8) Security & Best Practices
- Keep `~/.nanobot` private and do not commit it.
- Set `BRIDGE_TOKEN` to secure the bridge WebSocket.
- Use TLS and firewall when exposing endpoints beyond localhost.

9) Interview Cheat-sheet — One-page summary (talking points)
- Elevator pitch (15s): "Nanobot is a modular chatbot framework that connects LLMs to messaging channels via pluggable bridges and channels. It supports local and remote LLMs and includes a control UI and automation hooks."
- Architecture summary (30s): "Messages flow from user → channel/bridge → Python channel → message bus → agent loop (LLM + tools) → outbound. Components are modular so you can swap providers or add channels."
- Tech choices (30s): "Python async for concurrency, Node.js for WhatsApp libraries, Docker for reproducible deployments, Ollama for private LLM inference."
- Challenges & fixes (40s): "Bridging languages required a stable IPC (WebSocket). Handling platform differences (Windows `npm`) required explicit discovery and fallbacks in CLI."
- Demo plan (1-2 mins): show Control UI, start bridge, scan QR, send message from other device, show reply and logs.

10) Advanced opportunities & research directions
- Add a metrics DB (Prometheus + Grafana) and session analytics.
- Add Kubernetes manifests and Helm charts for production at scale.
- Add full MLOps: model evaluation, A/B/Canary tests, and drift detection for LLM outputs.

Appendix: Files of interest
- `nanobot/cli/commands.py` — CLI entrypoints and gateway control
- `nanobot/channels/whatsapp.py` — WhatsApp channel implementation
- `bridge/` — Node/TypeScript WhatsApp bridge
- `nanobot/web/control_ui.py` — Web UI server
- `~/.nanobot/config.json` — runtime config and credentials

---

End of expanded summary.
