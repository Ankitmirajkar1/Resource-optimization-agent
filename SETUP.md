# Setup Guide for Resource Optimization Agent

## Prerequisites

- Python 3.11+ or Docker
- Azure Subscription
- Azure Entra ID access
- Git (optional)

## Setup Option 1: Local Installation

### 1. Clone or Download the Project

```bash
# If using git
git clone <repo-url>
cd resource-optimization-agent

# Or download the zip file and extract
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Application

The application comes with default settings in `config/config.yaml`. Review and adjust if needed:

```bash
# Optional: Create .env file from template
copy .env.example .env  # Windows
cp .env.example .env   # macOS/Linux
```

### 5. Run Your First Scan

```bash
python main.py --scan
```

Follow the interactive prompts:
1. Enter your Azure Subscription ID
2. Authenticate with your Entra ID account (browser will open)
3. Select scan window (7, 15, or 30 days)
4. Choose resource groups to scan (or leave empty for all)
5. Wait for scan to complete

### 6. View Results

Results are displayed in the console and logged to:
- Console output
- `./logs/agent.log` (detailed logs)
- `./data/metrics.db` (SQLite database)

---

## Setup Option 2: Docker (On-Prem)

### 1. Build Docker Image

```bash
docker build -t resource-optimizer:latest .
```

### 2. Run with Docker Compose

```bash
docker-compose up -d agent
```

### 3. Run Scan in Container

```bash
docker-compose run agent --scan
```

### 4. View Logs

```bash
docker-compose logs -f agent
```

---

## Setup Option 3: Docker (Development)

For interactive development:

```bash
# Start shell in container
docker-compose run -it agent /bin/bash

# Inside container
python main.py --scan
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError"

**Solution:** Ensure virtual environment is activated:
```bash
# Windows
.\venv\Scripts\Activate.ps1

# macOS/Linux
source venv/bin/activate
```

### Issue: Azure Authentication Failed

**Possible causes:**
- Entra ID browser window didn't open
- Subscription ID is incorrect
- User doesn't have access to subscription

**Solution:**
- Ensure you have permission to access the Azure subscription
- Check your Entra ID credentials
- Run with `--debug` flag for more details

### Issue: No Resources Found

**Possible causes:**
- Specified resource groups don't exist
- No resources in selected groups
- Incorrect permissions

**Solution:**
- Verify resource group names
- Check Azure Portal for resources
- Ensure your account has read permissions

### Issue: Database Errors

**Solution:** Check database path in `config/config.yaml`:
```yaml
storage:
  type: "sqlite"
  sqlite:
    path: "./data/metrics.db"
```

Ensure the `data/` directory exists and is writable.

---

## First Run Checklist

- [ ] Python 3.11+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Azure Subscription ID obtained
- [ ] Entra ID user account ready
- [ ] Run: `python main.py --scan`
- [ ] Check logs: `./logs/agent.log`

---

## Next Steps

1. **Review Configuration:** Customize `config/config.yaml` for your environment
2. **Run Scheduled Scans:** Set up scheduled tasks (Windows) or cron jobs (Linux/macOS)
3. **Integrate with Systems:** Connect to incident management, ITSM platforms
4. **Enable Terraform:** Prepare for auto-execution in Phase 2

---

## Getting Help

1. Check `logs/agent.log` for detailed error messages
2. Review `SCOPE.md` for architecture and design details
3. Read service-specific README files in each `services/` subdirectory
4. Check Azure documentation for specific error codes

---

## Development Commands

```bash
# Run with debug logging
python main.py --scan --debug

# Run tests
pytest tests/ -v

# Format code
black services/ data/ config/

# Lint code
flake8 services/ data/ config/

# Check imports
isort --check services/ data/ config/
```

---

## Production Deployment (Coming Soon)

### Phase 2: Cloud Deployment

The application is designed to scale to cloud:

```bash
# Kubernetes deployment (future)
kubectl apply -f k8s/deployment.yaml

# Azure Container Instances
az container create --resource-group my-rg --name optimizer --image <registry>/optimizer:latest
```

### Database Migration

For production, migrate from SQLite to PostgreSQL:

1. Update `config.yaml`:
```yaml
storage:
  type: "postgresql"
  postgresql:
    host: "your-postgres-host"
    port: 5432
    database: "resource_optimizer"
```

2. Run migration script (coming in Phase 2)

---

## Support & Feedback

For issues or questions:
1. Check this guide and SCOPE.md
2. Review application logs
3. Check Azure service health
4. Contact the development team

---

**Last Updated:** April 20, 2026
