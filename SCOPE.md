# AI-Driven Resource Optimization Agent - Project Scope

**Project Start Date:** April 20, 2026  
**Build Approach:** Quick & Dirty MVP (Python + Terraform)  
**Deployment Model:** On-Prem (Docker Compose) → Cloud-Ready (K8s)

---

## 1. PROJECT OVERVIEW

An intelligent microservices-based agent that continuously scans Azure infrastructure, detects resource inefficiencies, and recommends optimizations. The agent operates in a scheduled interval model with user-driven approval workflows.

---

## 2. IN SCOPE ✅

### 2.1 Core Functionality

#### **A. Environment Scanning**
- **Supported Platforms (Phase 1):** Azure only
  - Azure VMs (CPU, memory, disk, network metrics)
  - Azure Kubernetes Service (AKS) pods
  - Azure Storage accounts
  - Future support: AWS CloudWatch (stubs ready)

- **Metrics Collected:**
  - CPU utilization (average, peak, p95)
  - Memory usage & pressure
  - Disk I/O & throughput
  - Network inbound/outbound
  - Scaling events (for AKS)
  - Timestamp & historical data

- **Data Collection Method:**
  - Native Cloud APIs (Azure Monitor Query API)
  - Scheduled intervals (user-configurable: 6-24 hours)
  - Historical window: User selectable (7, 15, or 30 days)

#### **B. Pattern Detection & Classification**

**Resource Classification:**
1. **Over-Provisioned**
   - Avg CPU utilization < 30% (configurable, ML-adjustable)
   - Low memory usage relative to allocation
   - Candidate for rightsizing

2. **Under-Provisioned**
   - Avg CPU > 80% or peak > 90%
   - Memory pressure detected
   - Frequent auto-scaling events or throttling
   - Candidate for upsizing or policy adjustment

3. **Optimally-Utilized**
   - CPU 30-80%, memory 40-75%
   - No scaling anomalies
   - No action recommended

**Advanced Detection:**
- Anomaly Detection: Isolation Forest (scikit-learn) for unusual patterns
- Seasonality Analysis: Prophet model for business hours vs. off-hours trends
- Weekly/Daily cycles: Detect expected peaks (Monday mornings, etc.)
- **Threshold Learning:** ML-based dynamic threshold calculation (Prophet/statistical percentile analysis)

#### **C. Intelligent Recommendations**

**Recommendation Types:**
- VM rightsizing (downsize/upsize)
- AKS pod resource request adjustments
- Storage optimization suggestions
- Auto-scaling policy tuning (future)

**Trade-off Framework:**
Users choose between two triggers:
1. **💰 Cost Priority:** Maximize cost savings (may accept slight performance risk)
2. **⚡ Performance Priority:** Optimize for performance (may accept higher costs)

**Recommendation Output:**
```
{
  "action": "downsize",
  "current_sku": "Standard_D4s_v3",
  "recommended_sku": "Standard_D2s_v3",
  "monthly_cost_savings": "$150",
  "annual_savings": "$1,800",
  "performance_risk_score": 0.15,  # 0-1 scale
  "cost_benefit": "$150/mo",
  "performance_impact": "2% potential latency increase",
  "triggers": {
    "cost": 150,
    "performance": 0.15
  }
}
```

#### **D. Approval Workflow**

- **Notification Channel:** Console warnings + Log file
- **Approval Method:** User prompted at runtime with formatted recommendations
  - 💰 Accept (Cost Priority)
  - ⚡ Accept (Performance Priority)
  - ⏭️ Skip/Defer
  - 📋 View Details

- **Audit Trail:** All decisions logged with timestamps
- **User Input:** Choose priority AFTER recommendations are generated (not pre-configured)
- **No Auto-Execution Yet:** Approvals only generate notifications (Phase 2)

#### **E. Data Storage**

**Phase 1 (Quick Build):**
- SQLite database (local file-based)
- Schema:
  - `resources` → Resource metadata
  - `metrics` → Time-series data (CPU, memory, etc.)
  - `recommendations` → Generated recommendations
  - `audit_log` → All decisions & changes
  - `user_preferences` → User configs & thresholds (dynamically set per scan)

**Phase 2+ (Scalability):**
- Option A: PostgreSQL + TimescaleDB (recommended for on-prem scale)
- Option B: InfluxDB Cloud (managed, time-series optimized)
- Option C: Azure SQL + Application Insights (native Azure)

#### **F. Logging & Monitoring**

- Python logging framework
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Logs written to: `./logs/agent.log`
- Log rotation: Max 100MB per file
- Future: ELK Stack integration for centralized logging
- Audit trail: All recommendations, approvals, and changes logged

#### **G. User Configuration & Authentication**

**Authentication:**
- Azure Entra ID (AAD) authentication
- User prompted to login at scan initiation
- Credentials used to query Azure Monitor API
- No hardcoded credentials

**User Input Points (At Runtime):**
1. **Azure Authentication:** Entra ID login prompt
2. **Scan Window:** 7, 15, or 30 days (prompt at scan time)
3. **Resource Groups:** Which RGs to scan (or all)
4. **Priority Decision:** AFTER recommendations shown (not pre-configured)
   - 💰 Cost Priority
   - ⚡ Performance Priority
   - 🔀 Balanced (default)
5. **Performance Risk Tolerance:** Low, Medium, High (per recommendation)
6. **Cost Savings Threshold:** Minimum monthly savings to show

**Config Format:** YAML file (`config/config.yaml`) for defaults, CLI prompts for runtime decisions

---

## 3. OUT OF SCOPE ❌

### What We're NOT Building (Yet)

1. **Auto-Execution**
   - No automatic terraform apply
   - No direct API calls to resize VMs
   - Recommendations only → Phase 2

2. **Other Cloud Platforms (Phase 1)**
   - AWS (stubs ready, not implemented)
   - GCP (future phase)
   - On-prem VMware (future phase)

3. **Advanced Use Cases**
   - Reserved Instances (RI) recommendation (Phase 2)
   - Spot instance suggestions (Phase 2)
   - Serverless migration suggestions (Phase 2)
   - Auto-scaling policy generation (Phase 2)

4. **Cost Optimization Beyond Rightsizing**
   - Licensing optimization
   - Data transfer cost analysis
   - Backup/snapshot cleanup

5. **UI/Dashboard (Phase 1)**
   - No web UI initially (Slack is the interface)
   - API endpoints (basic, for future integration)
   - Future: React/Vue dashboard

6. **Multi-Tenancy**
   - Single organization focus
   - User management (Phase 2)

7. **Real-Time Streaming**
   - Scheduled batch processing only
   - No live metric streaming

8. **Compliance/Security Scanning**
   - No security posture checks
   - No compliance rule enforcement

---

## 4. DELIVERABLES (MVP - Phase 1)

### Code Structure
```
resource-optimization-agent/
├── config/                     # User configuration
│   ├── config.yaml            # Main config (user edits this)
│   └── secrets.env            # Azure credentials
├── services/
│   ├── scanner/               # Metrics collection
│   │   ├── azure_scanner.py
│   │   └── metrics_fetcher.py
│   ├── analyzer/              # Pattern detection
│   │   ├── threshold_detector.py
│   │   ├── anomaly_detector.py
│   │   └── seasonality.py
│   ├── recommender/           # Recommendation engine
│   │   └── rightsizing.py
│   └── notifier/              # Approval workflow
│       └── slack_notifier.py
├── data/
│   ├── database.py            # SQLite abstraction
│   ├── models.py              # SQLAlchemy models
│   └── migrations/            # DB schema
├── scheduler/
│   └── jobs.py                # Cron job definitions
├── terraform/                 # IaC templates
│   ├── main.tf
│   └── variables.tf
├── logs/
│   └── agent.log              # Output logs
├── main.py                    # Entry point
├── requirements.txt           # Python dependencies
├── docker-compose.yml         # On-prem deployment
└── SCOPE.md                   # This file
```

### Key Files to Deliver
- ✅ Core 4 microservices (Scanner, Analyzer, Recommender, Notifier)
- ✅ SQLite data layer + models
- ✅ Configuration system (YAML-driven)
- ✅ Logging framework
- ✅ APScheduler setup
- ✅ Docker Compose for local dev
- ✅ Terraform templates (Azure resource definitions)
- ✅ Unit tests (basic)
- ✅ README with setup instructions

---

## 5. TECHNICAL REQUIREMENTS

### Technology Stack
- **Language:** Python 3.11+
- **Scheduler:** APScheduler
- **Cloud API:** Azure SDK (azure-monitor-query)
- **ML/Data:** scikit-learn, pandas, prophet
- **Database:** SQLite (Phase 1) → PostgreSQL (Phase 2)
- **ORM:** SQLAlchemy
- **Notifications:** slack-sdk, smtplib
- **IaC:** Terraform
- **Containerization:** Docker + Docker Compose
- **Logging:** Python logging module
- **Testing:** pytest

### Deployment Models
- **Phase 1 (Dev/On-Prem):** Docker Compose + APScheduler
- **Phase 2 (Production On-Prem):** K8s CronJob
- **Phase 3 (Cloud):** Azure Container Instances + Azure Logic Apps/Functions

### Python Version
- Minimum: Python 3.11
- Tested on: Python 3.11, 3.12

---

## 6. USER WORKFLOWS

### Workflow 1: Initial Setup
```
User runs: python main.py --scan
→ Prompt: Azure Entra ID login
→ Prompt: Select scan window (7/15/30 days)
→ Prompt: Select resource groups
→ Scanning begins...
→ Metrics collected from Azure Monitor
→ Analysis & recommendations generated
→ Recommendations displayed to user
→ Prompt: Choose priority per recommendation (Cost/Performance/Skip)
→ Decisions logged to audit trail
→ Reports saved
```

### Workflow 2: Scheduled Scan
```
Every 6/12/24 hours (or manual trigger):
  1. Scanner → Fetch Azure metrics (if credentials available)
  2. Analyzer → Detect patterns + classify resources using ML thresholds
  3. Recommender → Generate recommendations with cost/perf impact
  4. Notifier → Display recommendations in console + warnings
  5. Database → Store all results + audit log
  6. User → Prompted to choose priority for each recommendation
  7. Decisions → Logged to audit trail
```

### Workflow 3: User Approval
```
User sees recommendations in console:
  ┌─────────────────────────────────────────────────┐
  │ 🔧 Resource Optimization Recommendations        │
  ├─────────────────────────────────────────────────┤
  │ Resource: vm-prod-001                           │
  │ Current SKU: Standard_D4s_v3                    │
  │ Recommendation: Downsize to Standard_D2s_v3    │
  │ Monthly Savings: $150                           │
  │ Performance Risk: 15%                           │
  ├─────────────────────────────────────────────────┤
  │ [1] 💰 Cost Priority  [2] ⚡ Performance [3] Skip
  └─────────────────────────────────────────────────┘
  
  User enters: 1 (Cost Priority)
  → Decision logged to audit trail
  → (Phase 2) Triggers Terraform execution
```

---

## 7. SUCCESS CRITERIA

### Functional
- ✅ Successfully connect to Azure Monitor API via Entra ID
- ✅ Collect metrics for 10+ Azure resources
- ✅ Classify resources (over/under/optimal) using ML-calculated thresholds
- ✅ Detect anomalies (Isolation Forest works)
- ✅ Generate recommendations with cost/perf trade-offs
- ✅ Display recommendations in console with user prompts
- ✅ Accept user priority choices (Cost/Performance/Skip)
- ✅ Store all data + audit trail in SQLite
- ✅ Use Azure Pricing API for cost calculations

### Performance
- ✅ Full scan cycle completes in < 5 minutes
- ✅ Metrics stored efficiently (no DB bloat)
- ✅ Memory usage < 500MB during scan

### Documentation
- ✅ README with setup instructions
- ✅ config.yaml template with comments
- ✅ Code comments for complex logic (ML, anomaly detection)
- ✅ Deployment guide (Docker, future K8s)

---

## 8. ASSUMPTIONS & CONSTRAINTS

### Assumptions
- Azure subscription & credentials provided
- Slack workspace + webhook URL available
- User has Docker installed (for dev)
- Resources have consistent naming conventions

### Constraints
- **Phase 1 Focus:** Azure only (AWS stubs only)
- **No Auto-Execution:** Approvals only, no Terraform apply yet
- **Single Org:** No multi-tenancy support
- **Batch Processing:** No real-time streaming
- **Local Storage:** SQLite (not for production at scale)

---

## 9. FUTURE PHASES (Out of Scope Now)

### Phase 2: Execution & Automation
- [ ] Approval-triggered Terraform execution
- [ ] Rollback mechanism
- [ ] Change impact monitoring
- [ ] PostgreSQL migration

### Phase 3: Advanced Recommendations
- [ ] Reserved Instances (RI) optimization
- [ ] Spot instance suggestions
- [ ] Serverless migration analysis
- [ ] Cost forecasting

### Phase 4: Multi-Cloud & UI
- [ ] AWS support
- [ ] GCP support
- [ ] Web dashboard
- [ ] Mobile notifications
- [ ] User management

### Phase 5: Intelligence
- [ ] Predictive scaling
- [ ] Custom ML models
- [ ] Integration with FinOps tools
- [ ] Budget forecasting & alerts

---

## 10. FINAL DECISIONS (CONFIRMED)

✅ **Authentication:** Azure Entra ID (user prompted at scan time)  
✅ **Notifications:** Console warnings + Log file (no Slack)  
✅ **Priority Selection:** User prompted AFTER recommendations displayed (not pre-configured)  
✅ **Thresholds:** ML-based dynamic calculation (Prophet, percentile analysis)  
✅ **Approval Method:** Console prompts with numeric choices  
✅ **Cost Data:** Azure Pricing API  
✅ **Audit Trail:** All decisions logged to SQLite + console

---

## 11. SIGN-OFF

**Scope Approved By:** [Your name/confirmation needed]  
**Date:** April 20, 2026  
**Next Step:** Project scaffolding + infrastructure setup

---

**Ready to proceed?** Let me know:
- ✅ Any scope adjustments?
- ✅ Go ahead with project scaffolding?
