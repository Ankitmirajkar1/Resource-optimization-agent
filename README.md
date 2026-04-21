"""
Resource Optimization Agent
============================

An AI-driven microservices-based agent that continuously scans Azure infrastructure,
detects resource inefficiencies, and recommends optimizations.

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Authenticate with Azure
The agent will prompt you to log in using Entra ID when you run a scan.

### 3. Run a scan
```bash
python main.py --scan
```

## Project Structure

```
resource-optimization-agent/
├── config/                 # Configuration management
├── data/                   # Database layer & ORM models
├── services/
│   ├── scanner/           # Azure metrics collection
│   ├── analyzer/          # Pattern detection & ML
│   ├── recommender/       # Recommendation engine
│   └── notifier/          # User notifications
├── scheduler/             # Scheduled job execution
├── terraform/             # IaC templates
├── logs/                  # Application logs
├── main.py               # CLI entry point
└── utils.py              # Utility functions
```

## Configuration

Edit `config/config.yaml` to customize:
- Azure resource types to scan
- ML threshold settings
- Data retention policies
- Logging configuration

## Features

### Phase 1 (Current)
- ✅ Azure Entra ID authentication
- ✅ Scan VMs, AKS clusters, Storage accounts
- ✅ Collect CPU, memory, network metrics
- ✅ Console-based user interface
- ✅ SQLite database for metrics storage
- ✅ Audit logging

### Phase 2 (Upcoming)
- Recommendation generation with cost/performance trade-offs
- ML-based anomaly detection
- Seasonality analysis
- User approval workflow
- Cost calculation via Azure Pricing API

### Phase 3+ (Future)
- Auto-execution with Terraform
- AWS/GCP support
- Web dashboard
- Multi-tenancy
- Advanced ML models

## Documentation

- `SCOPE.md` - Complete project scope and requirements
- Individual service READMEs in each service directory

## Support

For issues or questions, refer to the documentation or check the logs in `./logs/agent.log`
"""
