"""Notification system for displaying recommendations and approval prompts."""

from typing import Dict, Optional
import logging

from data.logger import LoggerSetup
from config.config_loader import get_config
from utils import CLIPrompt

logger = LoggerSetup.get_logger(__name__)


class ConsoleNotifier:
    """Display recommendations and collect user input via console."""

    def __init__(self):
        """Initialize notifier."""
        self.config = get_config()
        self.notifications_config = self.config.get("notifications", {})

    def display_recommendation(self, recommendation: Dict, resource_name: str) -> Optional[str]:
        """
        Display a recommendation and prompt user for approval.

        Args:
            recommendation: Recommendation dict from RightSizingRecommender
            resource_name: Resource name for display

        Returns:
            User choice: 'cost', 'performance', or 'skip'
        """
        action = recommendation.get("action", "unknown")

        if action == "no_action":
            return None

        # Prepare display data
        if action == "downsize":
            cost_savings = recommendation.get("monthly_cost_savings", 0)
            perf_risk = recommendation.get("performance_risk_score", 0)
            display_action = f"Downsize: {recommendation.get('current_sku')} → {recommendation.get('recommended_sku')}"

        elif action == "upsize":
            cost_savings = recommendation.get("monthly_cost_increase", 0)
            perf_risk = 1 - recommendation.get("performance_gain_score", 0.5)
            display_action = f"Upsize: {recommendation.get('current_sku')} → {recommendation.get('recommended_sku')}"

        else:
            return None

        # Display recommendation
        CLIPrompt.print_header(f"RECOMMENDATION: {resource_name}")
        print(f"Action:        {display_action}")
        print(f"Cost Impact:   ${cost_savings:.2f}/month (${cost_savings*12:.2f}/year)")
        print(f"Performance Risk: {perf_risk*100:.0f}%")
        print(f"Confidence:    {recommendation.get('confidence', 0)*100:.0f}%")

        # Get user choice
        user_choice = CLIPrompt.prompt_priority_choice(resource_name, abs(cost_savings), perf_risk)

        return user_choice

    def display_scan_summary(self, scan_results: Dict):
        """
        Display scan summary.

        Args:
            scan_results: Results from Azure scanner
        """
        CLIPrompt.print_header("SCAN SUMMARY")
        print(f"Resources Scanned:")
        print(f"  VMs:                 {len(scan_results.get('vms', []))}")
        print(f"  AKS Clusters:        {len(scan_results.get('aks_clusters', []))}")
        print(f"  Storage Accounts:    {len(scan_results.get('storage_accounts', []))}")

        if scan_results.get("errors"):
            print(f"\nErrors Encountered:")
            for error in scan_results["errors"]:
                print(f"  ⚠️  {error}")

    def display_classification_result(self, classification: Dict):
        """
        Display classification result for a resource.

        Args:
            classification: Result from ThresholdDetector.classify_resource()
        """
        resource_name = classification.get("resource_name", "Unknown")
        classification_type = classification.get("classification", "unknown").upper()
        reason = classification.get("reason", "No reason provided")
        confidence = classification.get("confidence", 0)

        if classification_type == "OVER_PROVISIONED":
            emoji = "📉"
        elif classification_type == "UNDER_PROVISIONED":
            emoji = "📈"
        else:
            emoji = "✅"

        print(f"\n{emoji} {resource_name}")
        print(f"   Classification: {classification_type}")
        print(f"   Reason:         {reason}")
        print(f"   Confidence:     {confidence*100:.0f}%")

        # Display metrics if available
        metrics = classification.get("metrics", {})
        if metrics:
            print(f"   Metrics:")
            print(f"     CPU (Avg):  {metrics.get('avg_cpu', 0):.1f}%")
            print(f"     CPU (Peak): {metrics.get('peak_cpu', 0):.1f}%")
            if metrics.get("anomaly_count", 0) > 0:
                print(f"     Anomalies:  {metrics.get('anomaly_count', 0)} detected")

    def send_warning(self, title: str, message: str):
        """
        Send a warning notification.

        Args:
            title: Warning title
            message: Warning message
        """
        CLIPrompt.print_warning(f"{title}: {message}")
        logger.warning(f"{title}: {message}")

    def send_error(self, title: str, message: str):
        """
        Send an error notification.

        Args:
            title: Error title
            message: Error message
        """
        CLIPrompt.print_error(f"{title}: {message}")
        logger.error(f"{title}: {message}")

    def send_info(self, message: str):
        """
        Send an info notification.

        Args:
            message: Info message
        """
        CLIPrompt.print_info(message)
        logger.info(message)
