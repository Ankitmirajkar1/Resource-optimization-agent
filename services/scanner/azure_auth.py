"""Azure authentication and credential management."""

from typing import Optional

from azure.identity import DefaultAzureCredential, InteractiveBrowserCredential
from azure.core.exceptions import ClientAuthenticationError

from data.logger import LoggerSetup

logger = LoggerSetup.get_logger(__name__)


class AzureAuthManager:
    """Manage Azure authentication via Entra ID."""

    def __init__(self, use_interactive: bool = True):
        """
        Initialize Azure authentication manager.

        Args:
            use_interactive: Use interactive browser login if True
        """
        self.use_interactive = use_interactive
        self._credential = None
        self._subscription_id = None

    def authenticate(self, subscription_id: Optional[str] = None) -> bool:
        """
        Authenticate with Azure via Entra ID.

        Args:
            subscription_id: Azure subscription ID

        Returns:
            True if authentication successful, False otherwise
        """
        try:
            if self.use_interactive:
                logger.info("Starting interactive Azure authentication...")
                self._credential = InteractiveBrowserCredential()
            else:
                logger.info("Using default Azure credentials...")
                self._credential = DefaultAzureCredential()

            # Test credentials by getting a token
            token = self._credential.get_token("https://management.azure.com/.default")
            logger.info("Successfully authenticated with Azure")

            self._subscription_id = subscription_id
            return True

        except ClientAuthenticationError as e:
            logger.error(f"Azure authentication failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during authentication: {e}")
            return False

    def get_credential(self):
        """Get the Azure credential object."""
        if self._credential is None:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        return self._credential

    def get_subscription_id(self) -> Optional[str]:
        """Get the authenticated subscription ID."""
        return self._subscription_id

    def is_authenticated(self) -> bool:
        """Check if currently authenticated."""
        return self._credential is not None
