# MoneyMate AI Platform

MoneyMate AI is a production-ready AI Financial Advisor. It acts as a multi-agent financial copilot to help users understand their financial data, create budgets, analyze expenses, forecast cash flows, and reach their financial goals.

**Note:** This system provides educational insights and recommendations. It does not execute financial transactions or trades.

## System Architecture

The platform uses a decoupled architecture for maximum scalability:
- **Frontend**: Next.js, React, TypeScript, Tailwind CSS, shadcn/ui.
- **Backend**: FastAPI, Python, SQLAlchemy, PostgreSQL, Redis, Celery.
- **AI Engine**: OpenAI Responses API, LangGraph, LlamaIndex, pgvector.

## Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)

## Getting Started

1. Set up your environment variables:
   Create a `.env` file in the root and add necessary keys (e.g., `OPENAI_API_KEY`).

2. Start the services using Docker Compose:
   ```bash
   docker-compose up -d
   ```

   This will spin up:
   - PostgreSQL (with pgvector) on port `5432`
   - Redis on port `6379`
   - FastAPI Backend on port `8000`
   - Next.js Frontend on port `3000`

## Project Structure

- `/frontend`: Next.js application
- `/backend`: FastAPI application and AI agents
- `docker-compose.yml`: Infrastructure orchestration

## License

This software is **Proprietary** and is the intellectual property of Niranjan Bhagat (Copyright © 2026 Niranjan Bhagat).

**Ownership:**
Niranjan Bhagat is the original developer and sole owner of the original source code, architecture, documentation, UI/UX, and other original intellectual property created for this project.

**Permitted Use:**
Users are granted a limited license to view the source code and run the software locally for personal, non-commercial, or evaluation purposes.

**Prohibited Use:**
* **Commercial Use:** Strictly prohibited without explicit prior written permission.
* **Redistribution:** You may not sub-license, sell, or redistribute this software.
* **Modification:** Creating derivative works from the original code is prohibited.
* **Attribution:** Third parties cannot claim ownership or authorship of this original code.

**Third-Party Components:**
This project utilizes external open-source libraries (e.g., FastAPI, React, Next.js), which remain subject to their respective open-source licenses (such as MIT or Apache 2.0). This proprietary license does not claim ownership over any third-party dependencies, APIs (e.g., OpenAI, NVIDIA), or AI models.
# MONEYMATE-AI
