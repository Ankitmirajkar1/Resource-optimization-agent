"""CLI utilities for user interaction."""

from typing import Optional, List
import sys


# Detect if console supports Unicode (emoji)
def _supports_unicode():
    """Check if terminal supports Unicode."""
    try:
        if sys.platform == 'win32':
            # Windows console detection
            import io
            return isinstance(sys.stdout, io.TextIOWrapper) and sys.stdout.encoding and 'utf' in sys.stdout.encoding.lower()
        return True
    except:
        return False


UNICODE_SUPPORT = _supports_unicode()

# Define emoji/symbols based on platform
EMOJI = {
    'check': '✅' if UNICODE_SUPPORT else '[OK]',
    'warning': '⚠️' if UNICODE_SUPPORT else '[!]',
    'error': '❌' if UNICODE_SUPPORT else '[X]',
    'info': 'ℹ️' if UNICODE_SUPPORT else '[i]',
    'success': '✅' if UNICODE_SUPPORT else '[OK]',
    'arrow_down': '↓' if UNICODE_SUPPORT else 'v',
    'cost': '💰' if UNICODE_SUPPORT else '$',
    'perf': '⚡' if UNICODE_SUPPORT else '*',
    'skip': '⏭️' if UNICODE_SUPPORT else '>>',
    'header': '✨' if UNICODE_SUPPORT else '>>',
}


class CLIPrompt:
    """Handle user prompts and input."""

    @staticmethod
    def prompt_subscription_id() -> str:
        """Prompt for Azure subscription ID."""
        print("\n" + "=" * 60)
        print(f"{EMOJI['info']} AZURE AUTHENTICATION")
        print("=" * 60)
        subscription_id = input("Enter your Azure Subscription ID: ").strip()
        
        if not subscription_id:
            raise ValueError("Subscription ID cannot be empty")
        
        return subscription_id

    @staticmethod
    def prompt_window_days() -> int:
        """Prompt for scan window (7, 15, or 30 days)."""
        print("\n" + "=" * 60)
        print("SCAN WINDOW")
        print("=" * 60)
        print("Select the historical window for metrics analysis:")
        print("  [1] 7 days")
        print("  [2] 15 days")
        print("  [3] 30 days")
        
        while True:
            choice = input("Enter your choice (1-3): ").strip()
            if choice in ["1", "2", "3"]:
                return [7, 15, 30][int(choice) - 1]
            print(f"{EMOJI['error']} Invalid choice. Please enter 1, 2, or 3.")

    @staticmethod
    def prompt_resource_groups() -> Optional[List[str]]:
        """Prompt for resource groups to scan."""
        print("\n" + "=" * 60)
        print("RESOURCE GROUPS")
        print("=" * 60)
        print("Enter resource groups to scan (comma-separated)")
        print("Leave empty to scan ALL resource groups")
        
        rgs_input = input("Resource groups: ").strip()
        
        if not rgs_input:
            return None
        
        return [rg.strip() for rg in rgs_input.split(",")]

    @staticmethod
    def prompt_priority_choice(resource_name: str, cost_savings: float, perf_risk: float) -> str:
        """
        Prompt user to choose priority for a recommendation.

        Args:
            resource_name: Name of the resource
            cost_savings: Monthly cost savings
            perf_risk: Performance risk score (0-1)

        Returns:
            Choice: 'cost', 'performance', or 'skip'
        """
        print("\n" + "=" * 60)
        print(f"RECOMMENDATION: {resource_name}")
        print("=" * 60)
        print(f"Monthly Savings:    {EMOJI['cost']} ${cost_savings:.2f}")
        print(f"Performance Risk:   {EMOJI['warning']}  {perf_risk*100:.0f}%")
        print("\nChoose your priority:")
        print(f"  [1] {EMOJI['cost']} Cost (prioritize savings)")
        print(f"  [2] {EMOJI['perf']} Performance (minimize risk)")
        print(f"  [3] {EMOJI['skip']}  Skip this recommendation")
        
        while True:
            choice = input("Enter your choice (1-3): ").strip()
            if choice == "1":
                return "cost"
            elif choice == "2":
                return "performance"
            elif choice == "3":
                return "skip"
            print(f"{EMOJI['error']} Invalid choice. Please enter 1, 2, or 3.")

    @staticmethod
    def print_header(title: str):
        """Print a formatted header."""
        print("\n" + "=" * 60)
        print(f"{EMOJI['header']} {title}")
        print("=" * 60)

    @staticmethod
    def print_warning(message: str):
        """Print a warning message."""
        print(f"\n{EMOJI['warning']}  WARNING: {message}\n")

    @staticmethod
    def print_error(message: str):
        """Print an error message."""
        print(f"\n{EMOJI['error']} ERROR: {message}\n")

    @staticmethod
    def print_success(message: str):
        """Print a success message."""
        print(f"\n{EMOJI['check']} SUCCESS: {message}\n")

    @staticmethod
    def print_info(message: str):
        """Print an info message."""
        print(f"{EMOJI['info']}  {message}")
