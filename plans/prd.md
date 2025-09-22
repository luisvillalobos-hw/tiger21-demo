# PRD — Deal Sourcing PoC (Tavily-Based)

## 1) Summary

Build a lightweight proof-of-concept (PoC) that demonstrates how AI can surface investment / partnership opportunities using **Tavily Search API** to search across multiple public sources including **listing platforms (LoopNet, CREXi)**, **HUD datasets**, **Business Journal reports**, SEC filings, and other public news sources. Position this as an "art of the possible" showcase with a minimal but credible end-to-end flow: **search → extract → score → review → export**, with **inline citations** back to each source.

> **PoC thesis:** Using Tavily's AI-powered search API with limited engineering effort and full legal compliance, we can automatically detect signals of potential deals across multiple platforms through targeted search queries and present them in a triage UI that explains *why* an item is interesting, **citing** the exact source URL (e.g., LoopNet listing, HUD dataset page, Business Journal article) for validation.

---

## 2) Goals & Non-Goals

**Goals**

* Demonstrate automated discovery of potential opportunities via Tavily Search API
* Show explainable AI extraction/summarization (highlighted spans and evidence links)
* Provide a simple reviewer workflow (bookmark, ignore/dismiss, export to CSV/CRM)
* Establish a compliant search approach using Tavily API that respects source ToS

**Non-Goals**

* Full production hardening, scale, or extended connector library
* Complex portfolio analytics, forecasting, or valuation modeling
* Always-on real-time monitoring (PoC is batch or scheduled, not continuous)

---

## 3) Users & JTBD

* **Corp Dev / Investment Team** — "Help me find and triage fresh opportunities faster, with evidence."
* **Research / Market Intel** — "Cluster & summarize signals around themes/sectors/geos."
* **Account/BD Teams** — "Map opportunities to existing relationships & clients."

---

## 4) Assumptions

* We will use **Tavily Search API** to search across public sources including: (a) real estate platforms (LoopNet, CREXi), (b) public filings (SEC EDGAR), (c) news sources (Business Journals), and (d) government datasets (HUD). This approach ensures compliance without direct scraping.
* All searches respect legal/ToS through Tavily's compliant API; **no direct scraping or circumvention** of access controls.
* A single environment is sufficient for the PoC (no multi-tenant requirement).

---

## 5) Scope (PoC)

**In-Scope**

* **Tavily Search Integration** to query across multiple sources:
  
  * **Real Estate Platforms:** Search LoopNet and CREXi listings via Tavily's indexed content
  * **Public Filings:** SEC/EDGAR data accessible through targeted Tavily searches
  * **Government Datasets:** HUD properties, LIHTC awards, FHA multifamily data via Tavily search
  * **News & Trade Media:** Business Journals, deal announcements, and press releases via Tavily
  * **Domain-Specific Searches:** Targeted queries with site filters (e.g., site:loopnet.com, site:crexi.com)
  * **Internal Documents:** Optional direct ingestion of "Tiger network" PDFs/Docs if needed

* **Extraction** of key fields: company/property, domain/address, sector, stage, event type, date, geo, round/price (if present), partners, keywords, source link, **inline citation tokens** and evidence spans.
* **Opportunity scoring** (heuristic + LLM rubric) and **de-duplication**.
* **Reviewer UI** (feed + detail pane) with filter/sort and export, **showing inline citations** (e.g., [LoopNet], [CREXi], [HUD], [Business Journal]).

**Out-of-Scope (for PoC)**

* Deal pipeline management or CRM writeback beyond CSV export (read-only PoC; CRM API could be a follow-on).
* Automated outreach or sequencing.

---

## 6) Success Metrics (PoC)

* **Coverage:** System successfully queries and processes ≥ 90% of targeted sources via Tavily.
* **Precision (reviewer-judged):** ≥ 60% of surfaced items rated "Relevant".
* **Explainability:** 100% of surfaced items include at least one evidence highlight with source URL.
* **Triage speed:** Reviewers can disposition (bookmark/ignore) an item in ≤ 3 clicks.
* **Compliance:** Zero ToS violations through exclusive use of Tavily API.

> *PoC exit criteria are detailed in Section 12.*

---

## 7) Data Sources & Access Strategy

| Source                              | Access Mode                                                                | Notes                                                                                    |
| ----------------------------------- | -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| **Tavily Search API**               | Primary search interface for all public sources                           | API key required; respects rate limits; returns source URLs for citations                |
| **LoopNet**                         | Via Tavily search with site:loopnet.com filter                           | Returns listing URLs; no direct scraping needed                                          |
| **CREXi**                           | Via Tavily search with site:crexi.com filter                             | Returns property URLs; fully compliant approach                                          |
| **SEC EDGAR**                       | Via Tavily search for filings and company data                           | Searches public filings; includes filing URLs                                            |
| **HUD Datasets**                    | Via Tavily search for HUD properties and programs                        | Searches public HUD data; returns official page links                                    |
| **Business Journals**               | Via Tavily search across ACBJ network sites                              | Returns article URLs; respects paywalls                                                  |
| "Tiger network" docs                | Direct ingestion if needed (not via Tavily)                              | Optional: Redacted PDFs/Docs in secure bucket                                           |

**Compliance guardrails**

* Use Tavily API exclusively for web searches; no direct scraping of target sites
* Respect Tavily's rate limits and API usage policies
* **No attempts to access authenticated content** - only public data via Tavily
* Cache search results to minimize API calls
* Store source URLs and snippets from Tavily results for **inline citations**

---

## 8) Functional Requirements

1. **Agent Orchestration & Search Discovery**
   
   * **Central Orchestrator** receives search requests and distributes to domain agents
   * **Domain Agents** execute parallel Tavily searches with specialized query strategies:
     - Real Estate Agent: property-specific filters, market segments, cap rates
     - Government Agent: program names, LIHTC properties, subsidized housing
     - Financial Agent: company filings, M&A activity, partnership announcements  
     - News Agent: deal announcements, market trends, stakeholder movements
   * **Result Aggregation** with timeout handling and partial result support
   * **Agent Health Monitoring** with automatic failover to backup agents

2. **Distributed Information Extraction**
   
   * **Extraction Agent** processes results from all domain agents using Gemini 1.5 Flash
   * **Domain-Specific Processing**: Each domain agent pre-processes data with specialized prompts
   * **Structured Data Pipeline**: NER for entities, amounts, dates, addresses, participants
   * **Evidence Preservation**: Text spans + source URLs + agent attribution for full traceability

3. **Multi-Agent Opportunity Scoring**
   
   * **Scoring Agent** (Gemini 1.5 Pro) applies comprehensive rubric analysis
   * **Domain-Weighted Scoring**: Different weights for real estate vs. financial vs. news signals
   * **Cross-Agent Validation**: Scoring considers inputs from multiple agents
   * **Confidence Modeling**: Agent agreement levels influence final confidence scores

4. **Intelligent De-duplication & Clustering**
   
   * **Deduplication Agent** uses text-embedding-004 for semantic similarity
   * **Cross-Agent Entity Resolution**: Merge entities discovered by different domain agents
   * **Temporal Clustering**: Group related events across time and sources
   * **Smart Merge Logic**: Preserve best information from each agent's findings

5. **Reviewer Workflow**
   
   * Feed view with filters (source, sector, geo, date, score, keywords)
   * Item detail with evidence highlights and **inline citations** (clickable badges linking to source)
   * Quick actions: Bookmark, Ignore/Dismiss, Export

6. **Export**
   
   * CSV download of selected items; include all extracted metadata + **source name and URL** for each citation

7. **Agent Management & Settings**
   
   * **Agent Health Dashboard**: Monitor individual agent performance and costs
   * **Dynamic Agent Scaling**: Enable/disable agents based on demand and budget
   * **Model Selection**: Configure which GCP models to use for each agent type
   * **Search Strategy Tuning**: Adjust query parameters per domain agent

---

## 9) Non-Functional Requirements

* **Security:** ADK built-in IAM integration; Secret Manager for API keys; ADK agent sandboxing
* **Privacy/ToS:** ADK guardrails for data handling; automatic compliance checking; audit logging
* **Reliability:** ADK circuit breakers and retry policies; automatic failover; health monitoring
* **Performance:** ADK parallel execution engine; optimized message passing; intelligent load balancing
* **Scalability:** ADK auto-scaling on Cloud Run; dynamic agent provisioning; cost-aware scaling
* **Observability:** ADK Agent Monitor dashboard; built-in metrics; conversation tracing; cost analytics

---

## 10) AI / ML Requirements - GCP Model Garden Specifications

**ADK Agent Model Assignments:**

* **Central Orchestrator Agent:**
  - **Primary:** Gemini 1.5 Pro via ADK Model Connector
  - **Backup:** Gemini 1.0 Pro (ADK automatic fallback)
  - **ADK Features:** Model switching based on load and cost

* **Domain Search Agents:**
  - **Real Estate Agent:** Gemini 1.5 Flash via ADK Model Connector
  - **Government Data Agent:** Gemini 1.5 Flash via ADK Model Connector
  - **Financial Filings Agent:** Gemini 1.5 Pro via ADK Model Connector
  - **News & Media Agent:** Gemini 1.5 Flash via ADK Model Connector
  - **ADK Features:** Domain-specific fine-tuning support

* **Processing Support Agents:**
  - **Extraction Agent:** Gemini 1.5 Flash via ADK Model Connector
  - **Scoring Agent:** Gemini 1.5 Pro via ADK Model Connector
  - **Deduplication Agent:** text-embedding-004 via ADK Model Connector
  - **ADK Features:** Specialized tool integration

**Model Selection Criteria:**
- **Gemini 1.5 Pro**: Complex reasoning, orchestration, high-stakes decisions
- **Gemini 1.5 Flash**: High-volume, fast processing, cost-sensitive tasks  
- **Gemini 1.5 Flash**: Structured data extraction, classification, high-volume tasks
- **Embedding Models**: Similarity, clustering, deduplication

**ADK Grounding & Evidence:**
- **ADK Memory System**: Persistent context and source attribution
- **ADK Conversation Tracking**: Full audit trail of agent interactions
- **Cross-Agent Validation**: ADK built-in consensus mechanisms

**ADK Safety & Governance:**
- **ADK Guardrails**: Configurable safety policies per agent type
- **ADK Content Filtering**: Automatic screening of inputs/outputs
- **ADK Cost Controls**: Real-time budget monitoring and throttling

---

## 11) UX Requirements (Minimalist)

* **Feed:** Paginated cards with title, company/property, event type, score, date, **source badges** (LoopNet/CREXi/HUD/Business Journal/EDGAR) rendered as inline citation chips
* **Filters:** Source, sector, geo, date range, min score
* **Detail Pane:** Evidence highlights (inline), 1-click open original source, compact summary with **inline citation chips**
* **Citation UX:** Hover shows domain + fetched date; click opens the canonical URL in a new tab
* **States:** Empty, loading, error, no-results
* **Accessibility:** Keyboard nav for triage actions; semantic markup

---

## 12) Acceptance Criteria (PoC Exit)

* Given the targeted search queries, the system processes Tavily results with < 5% failures, each failure logged with cause
* For a reviewer-labeled validation subset, precision ≥ 0.60 on "Relevant" classification
* **Every surfaced item shows at least one inline citation chip** linked to its source (LoopNet, CREXi, HUD, Business Journal, etc.)
* Reviewers can export a CSV of selected items containing all key fields **including source name and URL**
* Compliance checklist completed; no violations detected through exclusive use of Tavily API

---

## 13) Architecture (PoC) - Google ADK Agent Mesh

**Proposed Stack (ADK-Based)**

* **Frontend:** React + Tailwind (minimalist UI, static hosting)
* **Backend API:** Node.js (Express/Fastify) with REST endpoints
* **Agent Framework:** Google Agent Development Kit (ADK) for agent orchestration
* **Agent Runtime:** ADK Agent Runtime on Cloud Run with auto-scaling
* **Agent Communication:** ADK built-in message passing and state management
* **Search Service:** Tavily API integration via ADK-managed agents
* **AI Models:** GCP Model Garden (Gemini 1.5 Pro/Flash, text-embedding-004) via ADK connectors
* **Storage:** Cloud Firestore for agent state; Cloud Storage for documents; pgvector for embeddings
* **Observability:** ADK Agent Monitor + Cloud Monitoring + OpenTelemetry

**ADK Agent Mesh Architecture**

### Central Orchestrator Agent (ADK Agent)
* **ADK Agent Type:** `orchestrator`
* **Model:** Gemini 1.5 Pro via ADK Model Connector
* **ADK Features:**
  - Built-in state management for request tracking
  - Automatic agent discovery and health monitoring
  - Parallel task distribution with timeout handling
  - Result aggregation with conflict resolution

### Specialized Domain Agents (ADK Agents)

#### 1. Real Estate Search Agent
* **ADK Agent Type:** `search_specialist`
* **Model:** Gemini 1.5 Flash via ADK Model Connector
* **ADK Configuration:**
  - Tool: Tavily API connector
  - Memory: Property search history and patterns
  - Guardrails: Real estate domain constraints

#### 2. Government Data Agent
* **ADK Agent Type:** `search_specialist`
* **Model:** Gemini 1.5 Flash via ADK Model Connector
* **ADK Configuration:**
  - Tool: Tavily API connector + Government data schemas
  - Memory: Regulatory compliance rules
  - Guardrails: Government data access policies

#### 3. Financial Filings Agent
* **ADK Agent Type:** `search_specialist`
* **Model:** Gemini 1.5 Pro via ADK Model Connector
* **ADK Configuration:**
  - Tool: Tavily API connector + SEC filing parsers
  - Memory: Corporate structure understanding
  - Guardrails: Financial data accuracy requirements

#### 4. News & Media Agent
* **ADK Agent Type:** `search_specialist`
* **Model:** Gemini 1.5 Flash via ADK Model Connector
* **ADK Configuration:**
  - Tool: Tavily API connector + News analysis tools
  - Memory: Market trend patterns
  - Guardrails: Source credibility filters

### Processing Support Agents (ADK Agents)

#### 5. Extraction Agent
* **ADK Agent Type:** `processor`
* **Model:** Gemini 1.5 Flash via ADK Model Connector
* **ADK Configuration:**
  - Tools: NER toolkit, address parser, date/amount extractors
  - Memory: Entity relationship mappings

#### 6. Scoring Agent
* **ADK Agent Type:** `evaluator`
* **Model:** Gemini 1.5 Pro via ADK Model Connector
* **ADK Configuration:**
  - Tools: Scoring rubric engine
  - Memory: Historical scoring patterns and feedback

#### 7. Deduplication Agent
* **ADK Agent Type:** `processor`
* **Model:** text-embedding-004 via ADK Model Connector
* **ADK Configuration:**
  - Tools: Vector similarity engine
  - Memory: Entity embeddings cache

**ADK Data Flow**
```
User Request → ADK Agent Runtime
                    ↓
              Orchestrator Agent
                    ↓
        ADK Parallel Task Distribution
                    ↓
    ┌───────────────┼───────────────┐
    ↓               ↓               ↓
Real Estate     Government     Financial
   Agent          Agent          Agent
    ↓               ↓               ↓
    └─── ADK Message Bus ──────────┘
                    ↓
         ADK Result Aggregation
                    ↓
        ┌─────────┼─────────┐
        ↓         ↓         ↓
   Extraction  Scoring  Dedup
     Agent     Agent    Agent
        ↓         ↓         ↓
        └─── ADK State ────┘
                    ↓
            Final Results → API → UI
```

---

## 14) API (ADK Agent Mesh Enabled)

**User-Facing Endpoints:**
* `GET /opportunities?filters=…` — list with pagination & filters
* `GET /opportunities/:id` — details with evidence and ADK agent attribution
* `POST /opportunities/export` — CSV export of selected IDs
* `GET /opportunities/:id/conversation` — ADK conversation trace for transparency

**ADK Agent Orchestration:**
* `POST /adk/search/orchestrate` — Trigger ADK agent mesh search
* `GET /adk/search/:conversationId/status` — Monitor ADK conversation progress
* `GET /adk/agents/health` — ADK agent runtime health via ADK API

**ADK Admin & Monitoring:**
* `GET /adk/agents` — ADK Agent Monitor dashboard data
* `POST /adk/agents/:agentId/configure` — Update ADK agent configuration
* `GET /adk/conversations` — ADK conversation history and metrics
* `PUT /adk/models` — Update model assignments via ADK

---

## 15) Data Model (ADK Agent Mesh)

**Core Entities**

* **Company**: id, name, domain, aliases, sector, geo, identifiers (ticker, registry id)
* **ADKConversation**: id, conversation_id, orchestrator_id, participants[], status, created_at
* **ADKMessage**: id, conversation_id, agent_id, message_type, content, timestamp, cost
* **SearchResult**: id, conversation_id, agent_id, source_domain, url, title, snippet, adk_attribution
* **Signal**: id, search_result_id, type, date, confidence, discovering_agent_id, adk_evidence[]
* **Opportunity**: id, company_id, title, summary, score, confidence, adk_conversation_id, created_at
* **Evidence**: id, opportunity_id, search_result_id, source_url, text_snippet, adk_validation_score

**ADK Management Entities**

* **ADKAgent**: id, agent_type, adk_config, model_assignment, health_status, total_cost
* **ADKExecution**: id, agent_id, conversation_id, start_time, end_time, tokens_used, cost
* **ADKModelUsage**: id, agent_id, model_name, requests_count, total_cost, date
* **ADKGuardrails**: id, agent_id, policy_type, rules[], violations_count

---

## 16) Observability & QA (ADK Agent Mesh)

**ADK Agent Monitor Dashboards:**
* **Built-in ADK Metrics**: Agent performance, conversation flows, cost tracking
* **ADK Agent Analytics**: Cross-agent interaction patterns, consensus analysis
* **ADK Cost Dashboard**: Real-time model usage, per-agent spend, budget alerts

**ADK Quality Assurance:**
* **ADK Conversation Tracing**: Full interaction history with agent attribution
* **ADK Consensus Tracking**: Multi-agent agreement scores and conflict resolution
* **ADK Guardrail Monitoring**: Policy violations, content filtering effectiveness

**ADK System Health:**
* **ADK Agent Runtime**: Health checks, auto-scaling metrics, deployment status
* **ADK Message Bus**: Communication latency, throughput, error rates
* **ADK State Management**: Memory usage, persistence performance, consistency checks

---

## 17) Risks & Mitigations (ADK Agent Mesh)

* **ADK Runtime Dependencies:** ADK built-in redundancy; Cloud Run multi-region; health monitoring
* **Model Cost Escalation:** ADK cost controls; automatic budget enforcement; model switching
* **Agent Coordination Complexity:** ADK conversation management; built-in timeout handling; failure recovery
* **Cross-Agent Inconsistencies:** ADK consensus mechanisms; validation workflows; quality scoring
* **ADK/GCP Vendor Lock-in:** ADK abstraction layer; model portability; export capabilities
* **Search Quality Variance:** ADK performance tracking; automatic agent tuning; quality metrics
* **ADK Learning Curve:** Comprehensive documentation; example implementations; staged rollout

---

## 18) Rollout & Phasing (ADK Agent Mesh)

* **Phase A — ADK Setup & Single Agent:** Setup ADK environment; deploy Real Estate agent with orchestrator
* **Phase B — Multi-Agent Foundation:** Add Government and Financial agents; ADK conversation management
* **Phase C — Full ADK Mesh:** Deploy all 7 agents; comprehensive ADK monitoring and guardrails
* **Phase D — ADK Optimization:** Advanced ADK features, agent learning, cost optimization
* **Phase E (Optional) — Advanced ADK:** Custom agent types, fine-tuning, advanced conversation patterns

---

## 19) "Art of the Possible" (Optional Enhancements)

* **Opportunity Graph:** Auto-link companies ↔ investors ↔ partners from search results; visualize clusters
* **Thematic Watchlists:** LLM classifies items into theses (e.g., "AI infra", "HealthTech RCM")
* **Daily/Weekly Briefing:** Digest email/slack with top-N opportunities from recent searches
* **Advanced Search Queries:** Natural language to Tavily query translation
* **CRM Enrichment:** Read-only match to existing contacts/accounts; export with IDs
* **Real-time Monitoring:** Continuous Tavily searches with webhooks for new results

---

## 20) Open Questions (ADK Agent Mesh)

1. **ADK Environment Setup:** What is our preferred ADK deployment model (managed vs. self-hosted) and GCP region?
2. **GCP Model Access:** Confirm ADK Model Connector access and quotas for Gemini 1.5 Pro/Flash, text-embedding-004 models
3. **ADK Cost Management:** What are the preferred ADK cost controls and budget alerting thresholds?
4. **ADK Agent Types:** Should we use standard ADK agent types or develop custom agent configurations?
5. **Agent Specialization Priority:** Which domain agents should be prioritized in ADK conversation flows?
6. **ADK Conversation Patterns:** Prefer orchestrated vs. peer-to-peer agent communication in ADK?
7. **ADK Guardrails:** What specific content policies and safety rules should be configured per agent?
8. **ADK Integration:** How should ADK agents integrate with existing Tiger21 systems and data sources?
9. **ADK Monitoring:** What ADK metrics and alerts are most critical for operational success?