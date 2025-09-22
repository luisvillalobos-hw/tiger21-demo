# PRD — Deal Sourcing PoC (AppRun + ADK Multi-Agent)

## 1) Summary

Build a **focused proof-of-concept** using **AppRun** frontend with **Google ADK multi-agent architecture** that demonstrates AI-powered investment opportunity discovery. The system will use an **ADK Orchestrator Agent** coordinating **3 specialized search agents** via **Tavily Search API**, with **PDF report generation** for saved searches.

> **PoC thesis:** Using AppRun UI with ADK's agent orchestration, we can demonstrate collaborative AI agents working together to discover and analyze investment opportunities, with professional PDF reports for stakeholder sharing.

---

## 2) Goals & Non-Goals

**Goals**
* Demonstrate **ADK agent orchestration** with Orchestrator + 3 specialized agents
* Show collaborative AI processing with agent-to-agent communication
* Provide reviewer workflow with **PDF report generation** for saved searches
* Build working multi-agent PoC in **3-4 days** using AppRun + ADK

**Non-Goals**
* 7+ agent complex mesh (keep to 4 agents total)
* Production scaling or real-time monitoring  
* Advanced ML pipelines beyond basic ADK capabilities
* Multi-user authentication (single-user PoC)

---

## 3) ADK Agent Architecture (5-Agent Pipeline)

**In-Scope**
* **ADK Orchestrator Agent** (Gemini 1.5 Pro) - coordinates search strategy and distributes tasks
* **Real Estate Search Agent** (Gemini 1.5 Flash) - LoopNet, CREXi, property listings via Tavily
* **Financial/News Agent** (Gemini 1.5 Flash) - SEC filings, Business Journals, deal announcements via Tavily
* **Government Data Agent** (Gemini 1.5 Flash) - HUD, LIHTC, government programs via Tavily
* **Synthesis Agent** (Gemini 1.5 Pro) - validates, deduplicates, and creates cohesive final report
* **PDF Report Generation** - professional reports for saved opportunity collections
* **AppRun UI** with ADK conversation monitoring and agent status display

**Out-of-Scope**
* Complex scoring algorithms beyond basic relevance + confidence
* Real-time notifications
* CRM integrations beyond CSV/PDF export
* Multi-tenant architecture (single-user PoC)

---

## 4) ADK + AppRun Architecture

**Stack**
* **Frontend:** AppRun TypeScript SPA with ADK conversation monitoring
* **Backend:** Node.js/Express API with ADK Agent Runtime integration
* **Agent Framework:** Google ADK with 4-agent configuration
* **AI Models:** Gemini 1.5 Pro (Orchestrator) + Gemini 1.5 Flash (3 specialists)
* **Search:** Tavily API integration across all search agents
* **Storage:** Firestore for ADK conversation state + results
* **Reports:** PDF generation with chart.js visualizations
* **Deployment:** Cloud Run with ADK Agent Runtime

**ADK Agent Mesh (Focused)**

### 1. Orchestrator Agent (ADK Agent)
* **ADK Agent Type:** `orchestrator`
* **Model:** Gemini 1.5 Pro via ADK Model Connector
* **Responsibilities:**
  - Parse user search intent and create strategy
  - Distribute tasks to 3 specialist agents in parallel
  - Synthesize results and resolve conflicts
  - Coordinate with Processing Agent for final output
* **ADK Features:**
  - Built-in state management for search orchestration
  - Parallel task distribution with timeout handling
  - Result aggregation with conflict resolution

### 2. Real Estate Search Agent (ADK Agent)
* **ADK Agent Type:** `search_specialist`  
* **Model:** Gemini 1.5 Flash via ADK Model Connector
* **Responsibilities:**
  - Tavily searches targeting LoopNet, CREXi, property platforms
  - Property-specific query optimization (cap rates, square footage, NOI)
  - Real estate market context and terminology
* **ADK Configuration:**
  - Tool: Tavily API connector with real estate site filters
  - Memory: Property search patterns and market terminology
  - Guardrails: Real estate data quality constraints

### 3. Financial/News Search Agent (ADK Agent)
* **ADK Agent Type:** `search_specialist`
* **Model:** Gemini 1.5 Flash via ADK Model Connector  
* **Responsibilities:**
  - Tavily searches for SEC filings, M&A announcements, funding rounds
  - Business Journal articles and trade publication monitoring
  - Financial metrics and deal valuation context
* **ADK Configuration:**
  - Tool: Tavily API connector with financial/news site filters
  - Memory: Financial terminology and market trend patterns
  - Guardrails: Source credibility and recency filters

### 4. Government Data Agent (ADK Agent)
* **ADK Agent Type:** `search_specialist`
* **Model:** Gemini 1.5 Flash via ADK Model Connector
* **Responsibilities:**
  - Tavily searches for HUD datasets, LIHTC properties, affordable housing programs
  - Government funding and subsidy program identification
  - Public housing and development opportunity discovery
* **ADK Configuration:**
  - Tool: Tavily API connector with government site filters
  - Memory: Government program terminology and data patterns
  - Guardrails: Public data access compliance

### 5. Synthesis Agent (ADK Agent)
* **ADK Agent Type:** `synthesizer`
* **Model:** Gemini 1.5 Pro via ADK Model Connector
* **Responsibilities:**
  - Validate information from all search agents
  - Deduplicate and merge related opportunities across sources
  - Create cohesive final report with cross-agent validation
  - Generate executive summary and investment insights
* **ADK Configuration:**
  - Tools: Cross-validation engine, deduplication logic, report generation
  - Memory: Historical synthesis patterns and validation rules
  - Guardrails: Information accuracy requirements and source verification

**ADK Conversation Flow**
```
User Search Request → AppRun UI
                          ↓
                 ADK Orchestrator Agent
                          ↓
            ADK Parallel Task Distribution
                          ↓
        ┌─────────────────┼─────────────────┼─────────────────┐
        ↓                 ↓                 ↓                 ↓
  Real Estate        Financial/News    Government Data   (All Results)
     Agent              Agent              Agent              ↓
        ↓                 ↓                 ↓           Synthesis Agent
        └─────────── ADK Message Bus ──────────────────────────┘
                          ↓
           Information Validation & Report Generation
                          ↓
              Final Report → AppRun UI → PDF Reports
```

---

## 5) Core Functions (ADK Multi-Agent)

### 1. ADK Search Orchestration
```typescript
// Orchestrator Agent initiates search conversation
async function orchestrateSearch(query: string, sources: string[]) {
  const conversation = await adk.createConversation({
    orchestrator: 'orchestrator-agent',
    participants: ['real-estate-agent', 'financial-news-agent', 'processing-agent']
  })
  
  // Orchestrator distributes tasks
  const searchTasks = await adk.distributeParallelTasks(conversation, {
    realEstate: { agent: 'real-estate-agent', query, sources: ['loopnet.com', 'crexi.com'] },
    financial: { agent: 'financial-news-agent', query, sources: ['bizjournals.com', 'sec.gov'] }
  })
  
  // Collect results and send to processing
  const rawResults = await adk.collectResults(searchTasks, { timeout: 30000 })
  const processedResults = await adk.sendMessage(conversation, 'processing-agent', {
    task: 'process_and_score',
    data: rawResults
  })
  
  return processedResults
}
```

### 2. Real Estate Agent (ADK Specialist)
```typescript
// Real Estate Search Agent implementation
const realEstateAgent = {
  agentType: 'search_specialist',
  model: 'gemini-1.5-flash',
  
  async handleSearchTask(task: SearchTask): Promise<SearchResults> {
    const tavily = this.getTool('tavily')
    const realEstateQuery = this.optimizePropertyQuery(task.query)
    
    const results = await tavily.search({
      query: `${realEstateQuery} site:loopnet.com OR site:crexi.com`,
      max_results: 10,
      include_domains: ['loopnet.com', 'crexi.com', 'realtor.com']
    })
    
    return this.extractPropertyMetadata(results)
  },
  
  optimizePropertyQuery(query: string): string {
    // Add real estate specific terms
    return `${query} multifamily OR office OR retail OR industrial property acquisition`
  }
}
```

### 3. Financial/News Agent (ADK Specialist)
```typescript
// Financial/News Search Agent implementation  
const financialNewsAgent = {
  agentType: 'search_specialist',
  model: 'gemini-1.5-flash',
  
  async handleSearchTask(task: SearchTask): Promise<SearchResults> {
    const tavily = this.getTool('tavily')
    const financialQuery = this.optimizeFinancialQuery(task.query)
    
    const results = await tavily.search({
      query: `${financialQuery} site:bizjournals.com OR site:sec.gov`,
      max_results: 10,
      include_domains: ['bizjournals.com', 'sec.gov', 'reuters.com']
    })
    
    return this.extractFinancialMetadata(results)
  },
  
  optimizeFinancialQuery(query: string): string {
    // Add financial/M&A terms
    return `${query} acquisition OR merger OR funding OR investment OR partnership`
  }
}
```

### 4. Processing Agent (ADK Processor)
```typescript
// Processing Agent for extraction and scoring
const processingAgent = {
  agentType: 'processor',
  model: 'gemini-1.5-flash',
  
  async processAndScore(rawResults: SearchResults[]): Promise<Opportunity[]> {
    const opportunities = []
    
    for (const result of rawResults) {
      const extracted = await this.extractStructuredData(result)
      const scored = await this.scoreOpportunity(extracted)
      const deduplicated = await this.checkDuplicates(scored, opportunities)
      
      if (!deduplicated.isDuplicate) {
        opportunities.push(scored)
      }
    }
    
    return opportunities.sort((a, b) => b.score - a.score)
  }
}
```

### 5. AppRun UI with ADK Integration
```typescript
// AppRun components with ADK conversation monitoring
const SearchForm = ({ state, actions }: AppRunComponent) => (
  <div className="search-form">
    <input 
      value={state.searchQuery}
      onChange={e => actions.updateQuery(e.target.value)}
      placeholder="Search for investment opportunities..."
    />
    <button onClick={() => actions.startADKSearch(state.searchQuery)}>
      Search with AI Agents
    </button>
    
    {state.adkConversation && (
      <ADKConversationMonitor conversation={state.adkConversation} />
    )}
  </div>
)

const ADKConversationMonitor = ({ conversation }: { conversation: ADKConversation }) => (
  <div className="adk-monitor">
    <h4>Agent Activity</h4>
    {conversation.participants.map(agent => (
      <div key={agent.id} className="agent-status">
        <span className={agent.status}>{agent.name}</span>
        <span className="task">{agent.currentTask}</span>
      </div>
    ))}
  </div>
)
```

---

## 6) Data Model (ADK + PDF Reports)

```typescript
// Core ADK Entities
interface ADKConversation {
  id: string
  conversationId: string        // ADK conversation ID
  orchestratorId: string        // Orchestrator agent ID
  participants: ADKAgent[]      // All agents in conversation
  status: 'active' | 'completed' | 'failed'
  searchQuery: string
  created_at: string
  total_cost: number
}

interface ADKAgent {
  id: string
  name: string                  // "Real Estate Agent", "Financial Agent", etc.
  agentType: 'orchestrator' | 'search_specialist' | 'processor'
  model: string                 // "gemini-1.5-pro", "gemini-1.5-flash"
  status: 'idle' | 'processing' | 'completed' | 'error'
  currentTask?: string
  results_count: number
  tokens_used: number
  cost: number
}

interface Opportunity {
  id: string
  company: string
  dealType: string              // "acquisition", "partnership", "listing", etc.
  amount?: string               // "$5M", "undisclosed", etc.
  location: string
  summary: string               // AI-generated summary
  relevanceScore: number        // 1-10 from Processing Agent
  confidence: number            // Cross-agent confidence score
  
  // ADK Attribution
  discoveringAgent: string      // Which agent found this
  adkConversationId: string     // Link back to ADK conversation
  processingAgentId: string     // Processing agent that scored it
  
  // Source Citation
  sourceUrl: string             // Original source for citation
  sourceDomain: string          // "loopnet.com", "bizjournals.com", etc.
  sourceType: 'real_estate' | 'financial' | 'news'
  
  // User Actions
  bookmarked?: boolean
  savedToReport?: boolean
  timestamp: string
}

// New: Saved Search & PDF Report Entities
interface SavedSearch {
  id: string
  name: string                  // User-defined name
  searchQuery: string           // Original search
  adkConversationId: string     // Link to ADK conversation
  opportunityIds: string[]      // Selected opportunities
  created_at: string
  last_updated: string
}

interface PDFReport {
  id: string
  savedSearchId: string
  title: string                 // Report title
  generatedBy: string           // User/system
  opportunities: Opportunity[]   // Full opportunity data
  summary: ReportSummary        // AI-generated summary
  charts: ReportChart[]         // Chart data for PDF
  pdfUrl?: string              // Generated PDF URL
  status: 'generating' | 'completed' | 'failed'
  created_at: string
}

interface ReportSummary {
  totalOpportunities: number
  avgScore: number
  topSectors: string[]
  topLocations: string[]
  dealValueRange: string
  keyInsights: string[]         // AI-generated insights
}

interface ReportChart {
  type: 'bar' | 'pie' | 'line'
  title: string
  data: any[]                   // Chart.js compatible data
  description: string           // AI description
}
```

---

## 7) API Endpoints (ADK + PDF Reports)

```typescript
// ADK Search Orchestration
// POST /api/adk/search
{
  "query": "multifamily acquisition Los Angeles",
  "sources": ["loopnet.com", "crexi.com", "bizjournals.com"],
  "agentConfig": {
    "orchestrator": "gemini-1.5-pro",
    "specialists": "gemini-1.5-flash"
  }
}
→ { "conversationId": "adk-conv-123", "status": "initiated" }

// GET /api/adk/conversation/:conversationId/status
→ {
  "status": "processing",
  "agents": [
    {
      "name": "Orchestrator Agent",
      "status": "coordinating",
      "currentTask": "Distributing search tasks"
    },
    {
      "name": "Real Estate Agent", 
      "status": "processing",
      "currentTask": "Searching LoopNet and CREXi"
    },
    {
      "name": "Financial Agent",
      "status": "processing", 
      "currentTask": "Searching Business Journals"
    },
    {
      "name": "Processing Agent",
      "status": "waiting",
      "currentTask": "Waiting for search results"
    }
  ],
  "progress": 65,
  "estimated_completion": "2024-01-15T10:35:00Z"
}

// GET /api/opportunities?conversationId=adk-conv-123
→ {
  "opportunities": [...],
  "total": 15,
  "adkMetrics": {
    "totalCost": 0.047,
    "tokensUsed": 3420,
    "agentPerformance": {...}
  }
}

// Saved Searches & PDF Reports
// POST /api/saved-searches
{
  "name": "LA Multifamily Q1 2024",
  "conversationId": "adk-conv-123",
  "opportunityIds": ["opp-1", "opp-2", "opp-5"]
}
→ { "savedSearchId": "search-456" }

// POST /api/saved-searches/:id/generate-pdf
{
  "title": "Investment Opportunities Report - LA Multifamily",
  "includeCharts": true,
  "sections": ["executive_summary", "opportunities", "market_analysis"]
}
→ { "reportId": "report-789", "status": "generating" }

// GET /api/reports/:reportId/status
→ {
  "status": "completed",
  "pdfUrl": "https://storage.googleapis.com/reports/report-789.pdf",
  "summary": {
    "totalOpportunities": 8,
    "avgScore": 7.2,
    "topSectors": ["Multifamily", "Mixed Use"],
    "estimatedGeneration": "2024-01-15T10:45:00Z"
  }
}

// GET /api/reports/:reportId/download
→ PDF file download

// ADK Management
// GET /api/adk/agents/health
→ {
  "agents": [
    {
      "id": "orchestrator-agent",
      "status": "healthy",
      "uptime": "99.9%",
      "avgResponseTime": "1.2s",
      "totalCost": 12.34
    }
  ]
}

// POST /api/adk/agents/configure
{
  "agentId": "real-estate-agent", 
  "config": {
    "model": "gemini-1.5-flash",
    "maxResults": 15,
    "timeout": 30000
  }
}
```

---

## 8) AppRun + ADK Implementation Plan

### Day 1: ADK Agent Setup
1. **ADK Environment & Agent Configuration**
   ```bash
   npm install @google-cloud/adk
   # Configure 4 agents: orchestrator + 3 specialists
   ```

2. **Core ADK Agents:**
   - Orchestrator Agent (conversation management)
   - Real Estate Search Agent (property focus)
   - Financial/News Search Agent (deals/M&A focus)
   - Processing Agent (extraction/scoring)

3. **Basic ADK Conversation Flow:**
   - Search request → Orchestrator → Parallel specialist tasks → Processing → Results

### Day 2: AppRun Frontend + ADK Integration  
1. **AppRun app with ADK monitoring:**
   ```bash
   npm create apprun-app deal-sourcing-adk
   cd deal-sourcing-adk
   npm install
   ```

2. **AppRun Components:**
   - SearchForm with ADK conversation trigger
   - ADKConversationMonitor (real-time agent status)
   - OpportunityFeed with agent attribution
   - SavedSearchManager

3. **ADK Backend API:**
   - Express server with ADK Runtime integration
   - Conversation status endpoints
   - Agent health monitoring

### Day 3: PDF Report Generation
1. **Report Generation Service:**
   - AI-powered report summarization
   - Chart.js integration for visualizations
   - PDF generation with Puppeteer

2. **AppRun Report UI:**
   - SavedSearch management interface
   - PDF generation triggers
   - Report download and sharing

### Day 4: Integration & Polish
1. **End-to-end testing with ADK agents**
2. **PDF report styling and charts**
3. **Deploy to Cloud Run with ADK Runtime**
4. **Performance optimization and error handling**

---

## 9) Success Criteria (ADK Multi-Agent + PDF)

* ✅ **ADK Agent Orchestration:** Orchestrator successfully coordinates 3 specialist agents
* ✅ **Multi-Agent Search:** Real Estate and Financial agents execute parallel searches via Tavily
* ✅ **Agent Collaboration:** Processing agent successfully combines results from multiple sources
* ✅ **ADK Conversation Monitoring:** AppRun UI shows real-time agent status and progress
* ✅ **Source Attribution:** Every result shows which agent discovered it + source citations
* ✅ **PDF Report Generation:** Saved searches generate professional PDF reports with charts
* ✅ **Agent Performance:** Individual agent metrics (cost, tokens, success rate) displayed
* ✅ **Response Time:** Full ADK search to results < 45 seconds
* ✅ **Working Demo:** Deployable multi-agent PoC with PDF generation

### PDF Report Requirements:
* ✅ **Executive Summary:** AI-generated overview of opportunities found
* ✅ **Opportunity Details:** Structured presentation of each opportunity with agent attribution
* ✅ **Charts & Visualizations:** Sector breakdown, geographic distribution, score distribution
* ✅ **Source Analysis:** Breakdown by source type (real estate platforms vs. news vs. financial)
* ✅ **Agent Performance:** Summary of which agents contributed most valuable results

---

## 10) File Structure (ADK + PDF)

```
deal-sourcing-adk/
├── src/                           # AppRun Frontend
│   ├── main.tsx                   # AppRun app entry
│   ├── components/
│   │   ├── SearchForm.tsx         # Search with ADK trigger
│   │   ├── ADKMonitor.tsx         # Real-time agent monitoring
│   │   ├── OpportunityFeed.tsx    # Results with agent attribution
│   │   ├── OpportunityCard.tsx    # Individual result + agent info
│   │   ├── SavedSearches.tsx      # Manage saved searches
│   │   └── ReportGenerator.tsx    # PDF report creation
│   ├── services/
│   │   ├── adkClient.ts           # ADK API integration
│   │   ├── reportsClient.ts       # PDF report API
│   │   └── websocket.ts           # Real-time ADK updates
│   └── types.ts                   # TypeScript interfaces
├── server/                        # Backend API + ADK
│   ├── server.ts                  # Express API with ADK integration
│   ├── agents/                    # ADK Agent Definitions
│   │   ├── orchestrator.ts        # Orchestrator Agent
│   │   ├── realEstateAgent.ts     # Real Estate Search Agent
│   │   ├── financialAgent.ts      # Financial/News Search Agent
│   │   └── processingAgent.ts     # Processing Agent
│   ├── services/
│   │   ├── adkRuntime.ts          # ADK Runtime management
│   │   ├── tavily.ts              # Tavily API client
│   │   ├── reportGenerator.ts     # PDF generation service
│   │   └── storage.ts             # Firestore integration
│   ├── routes/
│   │   ├── adk.ts                 # ADK conversation endpoints
│   │   ├── opportunities.ts       # Opportunity CRUD
│   │   ├── savedSearches.ts       # Saved search management
│   │   └── reports.ts             # PDF report endpoints
│   └── types.ts                   # Shared types
├── adk-config/                    # ADK Configuration
│   ├── agent-definitions.yaml     # Agent type definitions
│   ├── conversation-flows.yaml    # ADK conversation patterns
│   └── model-configs.yaml         # Gemini model assignments
├── reports/                       # PDF Report Templates
│   ├── templates/
│   │   ├── executive-summary.hbs  # Handlebars templates
│   │   ├── opportunity-detail.hbs
│   │   └── charts.hbs
│   └── styles/
│       └── report.css             # PDF styling
├── package.json
├── adk.config.js                  # ADK Runtime configuration
└── README.md
```

---

## 11) Environment Variables (ADK + PDF)

```bash
# .env
# Google Cloud & ADK
GOOGLE_CLOUD_PROJECT=deal-sourcing-poc
GOOGLE_APPLICATION_CREDENTIALS=./service-account.json
ADK_RUNTIME_URL=https://adk-runtime.googleapis.com
ADK_AGENT_CONFIG_PATH=./adk-config/

# AI Models
GEMINI_API_KEY=AIza-xxx
GEMINI_PRO_MODEL=gemini-1.5-pro
GEMINI_FLASH_MODEL=gemini-1.5-flash

# Search APIs  
TAVILY_API_KEY=tvly-xxx

# Storage
FIRESTORE_DATABASE_ID=deal-sourcing
STORAGE_BUCKET=deal-sourcing-reports

# PDF Generation
PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium
REPORT_TEMPLATE_PATH=./reports/templates/
REPORT_STORAGE_URL=https://storage.googleapis.com/deal-sourcing-reports/

# Server
PORT=3000
NODE_ENV=development

# ADK Agent Configuration
ADK_ORCHESTRATOR_TIMEOUT=60000
ADK_SPECIALIST_TIMEOUT=30000
ADK_MAX_PARALLEL_AGENTS=3
ADK_COST_LIMIT_PER_SEARCH=1.00
```

---

## 12) PDF Report Generation Details

### Report Structure
```typescript
interface PDFReportSections {
  executiveSummary: {
    totalOpportunities: number
    averageScore: number
    keyInsights: string[]           // AI-generated insights
    searchSummary: string           // What was searched
    agentPerformance: string        // Which agents found the best results
  }
  
  opportunities: {
    items: Opportunity[]            // Sorted by score
    groupedBySector: OpportunityGroup[]
    groupedByLocation: OpportunityGroup[]
  }
  
  analytics: {
    scoreDistribution: ChartData    // Bar chart of scores
    sectorBreakdown: ChartData      // Pie chart of sectors  
    sourceAnalysis: ChartData       // Bar chart of source performance
    geographicMap: ChartData        // Geographic distribution
  }
  
  agentAttribution: {
    agentPerformance: AgentMetrics[]  // Which agent found what
    costBreakdown: CostAnalysis       // Token usage and costs
    searchEfficiency: EfficiencyMetrics
  }
  
  appendix: {
    fullSearchQueries: string[]     // ADK conversation details
    sourceLinks: SourceReference[]   // All source URLs
    methodologyNotes: string        // How agents searched
  }
}
```

### Chart Generation
```typescript
// PDF Charts using Chart.js + Canvas
const generateReportCharts = async (opportunities: Opportunity[]): Promise<ReportChart[]> => {
  const charts = []
  
  // Sector breakdown pie chart
  const sectorData = _.groupBy(opportunities, 'sector')
  charts.push({
    type: 'pie',
    title: 'Opportunities by Sector',
    data: Object.entries(sectorData).map(([sector, opps]) => ({
      label: sector,
      value: opps.length,
      color: getSectorColor(sector)
    })),
    description: `Real estate opportunities dominate with ${sectorData['Real Estate']?.length || 0} listings...`
  })
  
  // Score distribution bar chart
  const scoreRanges = ['1-3', '4-6', '7-8', '9-10']
  charts.push({
    type: 'bar',
    title: 'Relevance Score Distribution', 
    data: scoreRanges.map(range => ({
      label: range,
      value: opportunities.filter(op => isInScoreRange(op.relevanceScore, range)).length
    })),
    description: 'Most opportunities scored in the 7-8 range, indicating good relevance...'
  })
  
  return charts
}
```

### PDF Generation Service
```typescript
// PDF generation with Puppeteer + Handlebars
const generatePDFReport = async (reportData: PDFReportSections): Promise<string> => {
  // Compile Handlebars templates
  const template = Handlebars.compile(
    await fs.readFile('./reports/templates/main-report.hbs', 'utf8')
  )
  
  // Generate charts as base64 images
  const chartImages = await Promise.all(
    reportData.analytics.charts.map(chart => generateChartImage(chart))
  )
  
  // Render HTML with data + charts
  const html = template({
    ...reportData,
    charts: chartImages,
    generatedAt: new Date().toLocaleDateString(),
    logo: await getBase64Logo()
  })
  
  // Generate PDF with Puppeteer
  const browser = await puppeteer.launch()
  const page = await browser.newPage()
  await page.setContent(html, { waitUntil: 'networkidle0' })
  
  const pdfBuffer = await page.pdf({
    format: 'A4',
    margin: { top: '1in', bottom: '1in', left: '1in', right: '1in' },
    displayHeaderFooter: true,
    headerTemplate: '<div style="font-size:10px; text-align:center;">Investment Opportunities Report</div>',
    footerTemplate: '<div style="font-size:10px; text-align:center;">Page <span class="pageNumber"></span></div>'
  })
  
  await browser.close()
  
  // Upload to Cloud Storage
  const fileName = `report-${Date.now()}.pdf`
  const file = storage.bucket(STORAGE_BUCKET).file(fileName)
  await file.save(pdfBuffer, { metadata: { contentType: 'application/pdf' } })
  
  return `https://storage.googleapis.com/${STORAGE_BUCKET}/${fileName}`
}
```

---

## 13) Effort Estimate (ADK Multi-Agent + PDF)

- **ADK Environment Setup & Agent Configuration:** 6-8 hours
- **4-Agent Implementation (Orchestrator + 3 Specialists):** 8-12 hours
- **AppRun UI with ADK Conversation Monitoring:** 6-8 hours  
- **PDF Report Generation Service:** 6-8 hours
- **AppRun Report Management UI:** 4-6 hours
- **Integration Testing & ADK Conversation Flow:** 4-6 hours
- **Deployment with ADK Runtime & Cloud Storage:** 3-4 hours

**Total: 37-52 hours (5-7 days with proper ADK/multi-agent architecture)**

### Complexity Breakdown:
- **ADK Learning Curve:** 8-12 hours (agent configuration, conversation patterns)
- **Multi-Agent Coordination:** 6-8 hours (orchestration, result synthesis)  
- **PDF Generation:** 6-8 hours (charts, templates, styling)
- **AppRun + Real-time Updates:** 4-6 hours (WebSocket integration)

## 14) Risk Mitigation (ADK + PDF)

**ADK Technical Risks:**
- **Agent coordination complexity:** Start with simple conversation patterns, expand gradually
- **ADK Runtime dependencies:** Use Cloud Run with health checks and auto-restart
- **Model cost escalation:** Implement ADK cost controls and budget monitoring
- **Cross-agent data consistency:** Use ADK built-in state management and validation

**PDF Generation Risks:**
- **Chart rendering failures:** Fallback to text-based analytics if charts fail
- **PDF generation timeouts:** Async generation with status polling
- **Storage/download issues:** Multiple storage options (Cloud Storage + local backup)

**Business Risks:**
- **Agent result quality variance:** Manual validation set for each agent type
- **PDF report relevance:** Template A/B testing with stakeholder feedback
- **User adoption complexity:** Simplified UI with progressive disclosure of ADK details

## 15) Next Steps (Post-PoC)

If ADK multi-agent PoC demonstrates value:

1. **Advanced ADK Features:** 
   - Custom conversation patterns
   - Agent learning and fine-tuning
   - Dynamic agent scaling based on demand

2. **Enhanced PDF Reports:**
   - Interactive PDF forms
   - Automated email delivery
   - Template customization per user

3. **Production Hardening:**
   - Multi-user authentication
   - Real-time monitoring dashboard
   - Advanced cost optimization

4. **Expanded Agent Mesh:**
   - Government data specialist agent
   - CRM integration agent  
   - Competitive intelligence agent

This refined approach maintains the sophisticated ADK multi-agent architecture while ensuring deliverable scope and adding the requested PDF report generation capability. The result will be a compelling demonstration of collaborative AI agents working together with professional report output.