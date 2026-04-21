"""Main entry point for the Resource Optimization Agent."""

import sys
import argparse
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config.config_loader import get_config
from data.logger import LoggerSetup
from data.database import init_database
from services.scanner.azure_auth import AzureAuthManager
from services.scanner.azure_scanner import AzureScanner
from utils import CLIPrompt

logger = None


def init_app():
    """Initialize the application."""
    global logger
    
    # Setup logging
    logger = LoggerSetup.setup()
    logger.info("Resource Optimization Agent started")
    
    # Initialize database
    db_manager = init_database()
    logger.info("Database initialized")
    
    return db_manager


def run_scan():
    """Execute a resource scan."""
    global logger
    
    db_manager = init_app()
    
    try:
        # Step 1: Get subscription ID from user
        subscription_id = CLIPrompt.prompt_subscription_id()
        logger.info(f"Subscription ID: {subscription_id}")
        
        # Step 2: Authenticate with Azure
        auth_manager = AzureAuthManager(use_interactive=True)
        if not auth_manager.authenticate(subscription_id):
            CLIPrompt.print_error("Failed to authenticate with Azure")
            return False
        
        CLIPrompt.print_success("Authenticated with Azure")
        
        # Step 3: Get scan window
        window_days = CLIPrompt.prompt_window_days()
        logger.info(f"Scan window: {window_days} days")
        
        # Step 4: Get resource groups
        resource_groups = CLIPrompt.prompt_resource_groups()
        if resource_groups:
            logger.info(f"Scanning RGs: {', '.join(resource_groups)}")
        else:
            logger.info("Scanning all resource groups")
        
        # Step 5: Start scanning
        CLIPrompt.print_header("SCANNING AZURE RESOURCES")
        
        scanner = AzureScanner(auth_manager.get_credential(), subscription_id)
        scan_results = scanner.scan(window_days=window_days, resource_groups=resource_groups)
        
        # Display results
        CLIPrompt.print_header("SCAN RESULTS")
        print(f"VMs Found:              {len(scan_results['vms'])}")
        print(f"AKS Clusters Found:     {len(scan_results['aks_clusters'])}")
        print(f"Storage Accounts Found: {len(scan_results['storage_accounts'])}")
        
        if scan_results['errors']:
            print(f"\nErrors during scan:")
            for error in scan_results['errors']:
                print(f"  {error}")
        
        logger.info("Scan completed successfully")
        return True
        
    except KeyboardInterrupt:
        logger.info("Scan cancelled by user")
        print("\n\n[CANCELLED] Scan cancelled by user")
        return False
    except Exception as e:
        logger.error(f"Scan failed: {e}", exc_info=True)
        CLIPrompt.print_error(f"Scan failed: {e}")
        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AI-Driven Resource Optimization Agent"
    )
    
    parser.add_argument(
        "--scan",
        action="store_true",
        help="Run a resource scan"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    
    args = parser.parse_args()
    
    if args.scan:
        success = run_scan()
        sys.exit(0 if success else 1)
    else:
        parser.print_help()
        sys.exit(0)


if __name__ == "__main__":
    main()
