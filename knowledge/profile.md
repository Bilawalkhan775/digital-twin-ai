# Muhammad Bilawal Khan — Professional Knowledge Profile

> Source of truth: résumé supplied October 2026, supplemented with the Digital Twin AI project developed and deployed in October 2026, and owner-confirmed current employment and ERP scope in December 2026. For external portfolio content, cite the public website URL; do not infer unverified portfolio details.

## Identity and Professional Summary
Muhammad Bilawal Khan is a software engineer with experience in mobile application development, web development, backend API implementation, IoT integrations, real-time monitoring dashboards, security-oriented development, and applied machine learning research. He has worked with Python, Java, PHP, JavaScript, Flutter, Laravel, SQL, SQLite, and associated frameworks. He currently works at Top Tier Ventures as ERP Developer and Project Coordinator (October 2026–present, confirmed by the profile owner in December 2026). His recent work includes Odoo 18 ERP development and QA. Previously he worked as Software Developer at Govt Innovation Lab (February 2025–August 2026).

Portfolio: https://bilawalkhan775.github.io/
GitHub: https://github.com/Bilawalkhan775
Digital Twin AI source: https://github.com/Bilawalkhan775/digital-twin-ai
Previously hosted Digital Twin AI frontend: https://digital-twin-ai-3gv.pages.dev/

## Education
BS Software Engineering, BUITEMS Takatu Campus, 2020–2024. CGPA: 3.46.

## Employment — Top Tier Ventures
Role: ERP Developer and Project Coordinator. Dates: October 2026–present (owner-confirmed December 2026).
Public scope: Odoo 18 ERP development and quality assurance (QA). No specific client names, internal systems, infrastructure, private repositories, implementation details, metrics, or responsibilities beyond the confirmed scope are supplied for public use.

## Employment — Govt Innovation Lab
Role: Software Developer. Dates: February 2025–August 2026.
Contributed to Eye Smart Helmet Monitoring System, Water Quality Kit Application, IoT Dashboard, and Bridge Application. Work covered mobile applications, IoT integration, real-time monitoring, web dashboards, and system development. Avoid inventing team size or quantified outcomes.

## Employment — BISSTC
Role: Web Developer. Dates: November 2024–January 2025.
Implemented server-side validation, security features, and backend API logic as a junior web developer.

## Employment — PSEB / Ultrasoft Systems
Role: Cybersecurity Apprentice. Date: September 2024.
Conducted more than 10 web penetration tests and identified/mitigated more than five vulnerabilities, as documented in the résumé.

## Employment — MV Solutions Inc, Canada (Remote)
Role: Mobile Application Developer. Dates: April 2024–August 2024.
Developed a Flutter-based mobile application and optimized its performance; résumé reports a 25% reduction in load times.

## Employment — Gul Technologies
Role: Mobile Application Developer. Dates: January 2024–April 2024.
Designed and implemented the Eye Smart Helmet monitoring web portal, including dynamic sensor-data visualizations and safety reporting for underground mining.

## Project — Digital Twin AI | Personal AI Portfolio Assistant
Developed and deployed a recruiter-facing AI chatbot that answers questions about Muhammad Bilawal Khan's professional background using a retrieval-augmented generation (RAG) knowledge base.
Backend: Python and FastAPI. Frontend: React and Vite, previously deployed on Cloudflare Pages.
Retrieval: ChromaDB vector store; SentenceTransformer embeddings (all-MiniLM-L6-v2); BM25 keyword search; reciprocal rank fusion; Cross-Encoder reranking (ms-marco-MiniLM-L6-v2). Structured profile passages are retrieved before LLM generation.
AI providers: default order Groq, Google Gemini, then OpenRouter; the last successful provider is preferred for each conversation. Unconfigured providers are skipped, and provider-failover behavior was tested in development.
Memory and security: Upstash Redis conversation history keyed by conversation ID; signed tokens authorize access to individual conversations, not user authentication. FastAPI applies CORS, uses process-local chat/history quotas, and reads secrets from environment variables. API health, chat and history routes are /api/health, /api/chat and /api/history.
Previous deployment: Oracle Cloud Linux VM, CPU-only PyTorch, systemd service, Nginx reverse proxy, DuckDNS hostname, Let's Encrypt HTTPS, and Cloudflare Pages. A health endpoint and live chat interaction were tested. The Oracle Cloud backend is no longer hosted; a replacement hosting provider has not been selected.
Previous frontend URL: https://digital-twin-ai-3gv.pages.dev/ (working public API not confirmed).
Repository: https://github.com/Bilawalkhan775/digital-twin-ai
Important scope: Do not claim a production-scale deployment, voice integration, quantitative performance improvements, or formal security certification for Digital Twin AI unless separately verified.

## Project — HIMS / KaleemUllah Hospital Inventory Management System
Developed a desktop hospital inventory management application with Supplier and Sales Accounts modules, cloud connectivity, and backup features.

## Project — IoT Dashboard
Developed dynamic Laravel IoT dashboards for real-time sensor monitoring, device management, analytics, API integration, and data visualization.

## Project — Bridge Application
Worked on an application enabling SMS-based IoT communication, message processing, synchronization, and cloud integration workflows.

## Project — Eye Smart Helmet Lamp Monitoring System
Project dates and backend language/framework are not specified in the supplied project entry. Developed mobile and web components for underground miner safety monitoring. Mobile application uses Bluetooth Low Energy (BLE) to obtain smart-lamp data, display graphs and analytics, store data, and synchronize with the cloud using sessions and TOTP. Web portal and APIs provide analytics, session management, user management, and TOTP-secured API workflows. Documentation does not establish that this backend used Python, React, or camera processing. Do not attribute all mobile-side features to backend APIs.

## Project — OrthoSphereMCQ
Developed a digital MCQ assessment management system involving question banks, user management, token-based access, result processing, reporting, and mail-server features.

## Project — Alfalah Builders Web Portal
Project date is not specified in the supplied résumé. Built a web portal managing construction transactions, schemes, and contractor data. Implemented plain-PHP APIs, session management, dynamic screens, analytics, and insights.

## Project — MV Solutions Dashboard Application
Developed a dashboard application with API integration, responsive screens, JWT authentication and session management, offline caching, analytics, and user management.

## Project — Water Quality Kit
Developed or contributed to mobile application and monitoring dashboard work for a sensor-connected water quality kit. Prior knowledge references Bluetooth sensor communication, data visualization and device management. The October 2026 CV confirms the project but does not specify its full hardware architecture, numeric results, or individual ownership of every component.

## Research — Undergraduate Thesis: Android Application Vulnerability Detection
Prior chatbot profile describes reverse engineering Android applications, constructing a dataset of selected mobile-app vulnerabilities, and training and evaluating a deep-learning approach for vulnerability analysis. This research is not listed in the October 2026 CV; retain as owner-provided historical profile information, not externally verified work. Do not invent architecture, benchmark figures, or publication history.

## Research — GTD Data Analytics
Earlier profile describes analysis of the Global Terrorism Database with a focus on South Asia. Not listed in the October 2026 CV; treat as owner-provided historical knowledge, without inventing quantitative findings.

## Research — Stress Detection
Earlier profile describes designing and evaluating stress-detection models using machine-learning algorithms. Not listed in the October 2026 CV; treat as owner-provided historical knowledge without inventing methods or measured scores.

## Project — JEdit Customization
Earlier profile describes adding modules and re-engineering functions in a Java-based text editor. Not documented in the October 2026 CV; treat as owner-provided historical project knowledge.

## Additional System Design — Digital Twin AI
- Designed the assistant to answer recruiter and visitor questions against a curated Markdown professional profile rather than rely solely on general LLM knowledge.
- Implemented hybrid search: dense retrieval with sentence embeddings and ChromaDB plus BM25 lexical retrieval, combined by reciprocal rank fusion and reranked with a Cross-Encoder.
- Implemented a multi-provider LLM router with fallbacks across Groq, OpenRouter, and Gemini to improve resilience when one provider fails. The code-defined default order is Groq, Gemini, OpenRouter; the most recently successful provider is preferred for a conversation.
- Integrated Upstash Redis REST for conversation state, signed tokens for conversation access, and frontend persistence for returning visitors.
- Deployed a Python FastAPI backend on an Oracle Linux VM with systemd supervision, Nginx proxy, HTTPS through Let's Encrypt, and a publicly accessible React/Vite frontend hosted on Cloudflare Pages.
- Added server health checks, CORS configuration and protected secret storage using environment configuration.
- Dockerized the backend and frontend in December 2026: CPU-only PyTorch, non-root backend container, React static build served by Nginx, Compose networking and named volumes for Hugging Face model cache and ChromaDB index. The knowledge index is rebuilt from Markdown at startup.
- Added GitHub Actions checks for offline backend tests, frontend lint/build, and a container readiness smoke test. Verified both Docker containers healthy, tested chat with Groq and OpenRouter and browser conversation restoration locally. All three CI jobs passed on PR #3.
- Earlier Oracle Cloud deployment is historical; the replacement public backend hosting provider has not been selected. Local and CI validation do not establish production-scale performance or availability.

## Core Competencies
Odoo 18 ERP development and QA, Python (scikit-learn, OpenCV, YOLO), Java (JavaFX, Spring Boot, JFrame), C++, PHP, JavaScript, Laravel, Flutter, Git/GitHub, GitHub Actions CI/CD, Scrum, Power BI, Excel, Seaborn, SQL, SQLite, MySQL, IoT, Bluetooth Low Energy, backend REST APIs, FastAPI, retrieval-augmented generation, ChromaDB, and React. Python RAG stack and its deployment are documented by Digital Twin AI; distinguish professional employment from independent project experience.

## Honors and Awards
Red Team Regional Winner, Ignite Cybersecurity Hackathon 2024. National Finalist, Ignite Cybersecurity Hackathon 2023 and 2024.

## Certifications
Google Cybersecurity Course (Coursera). Machine Learning Specialization (Coursera / DeepLearning.AI). Neural Networks and Deep Learning (Coursera / DeepLearning.AI).

## Contact and Public Links
- Portfolio: https://bilawalkhan775.github.io/
- GitHub: https://github.com/Bilawalkhan775
- Digital Twin AI source: https://github.com/Bilawalkhan775/digital-twin-ai
- Previously hosted Digital Twin AI frontend: https://digital-twin-ai-3gv.pages.dev/
- Personal phone number and email address are intentionally excluded from this public RAG knowledge file.

## Answering Guidance
Answer recruiters using this profile as the grounding source; give specific role dates and project examples, without inventing credentials, metrics, present employment, or responsibilities. Distinguish building backend API endpoints from integrating third-party APIs. The public portfolio may be linked, but do not assert its project details without independently verifying them. Earlier knowledge-profile entries not documented in the current CV should be described carefully as owner-provided project context, not as current employment. Do not reveal private configuration, API keys or internal IP addresses. If a detail is absent, say it is not documented.
