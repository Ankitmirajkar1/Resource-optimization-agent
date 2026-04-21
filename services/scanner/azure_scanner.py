"""Azure resource scanner for collecting metrics."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional

from azure.monitor.query import MetricsQueryClient
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.containerservice import ContainerServiceClient
from azure.mgmt.storage import StorageManagementClient
from azure.identity import DefaultAzureCredential

from config.config_loader import get_config
from data.logger import LoggerSetup
from data.models import Resource, Metric, ResourceTypeEnum
from services.scanner.azure_auth import AzureAuthManager

logger = LoggerSetup.get_logger(__name__)


class AzureScanner:
    """Scan Azure resources for metrics."""

    def __init__(self, credential, subscription_id: str):
        """
        Initialize Azure scanner.

        Args:
            credential: Azure credential object
            subscription_id: Azure subscription ID
        """
        self.credential = credential
        self.subscription_id = subscription_id
        self.config = get_config()
        
        # Initialize Azure clients
        self.metrics_client = MetricsQueryClient(credential=credential)
        self.compute_client = ComputeManagementClient(credential, subscription_id)
        self.aks_client = ContainerServiceClient(credential, subscription_id)
        self.storage_client = StorageManagementClient(credential, subscription_id)

    def scan(self, window_days: int = 7, resource_groups: Optional[List[str]] = None) -> Dict:
        """
        Scan Azure resources and collect metrics.

        Args:
            window_days: Historical window for metrics (7, 15, or 30)
            resource_groups: Specific RGs to scan (None = all)

        Returns:
            Dictionary with scan results
        """
        logger.info(f"🔍 Starting Azure scan (window: {window_days} days)...")

        scan_results = {
            "timestamp": datetime.utcnow().isoformat(),
            "subscription_id": self.subscription_id,
            "window_days": window_days,
            "vms": [],
            "aks_clusters": [],
            "storage_accounts": [],
            "errors": []
        }

        try:
            # Scan VMs
            logger.info("Scanning Virtual Machines...")
            vms = self._scan_vms(window_days, resource_groups)
            scan_results["vms"] = vms
            logger.info(f"Found {len(vms)} VMs")

        except Exception as e:
            error_msg = f"Error scanning VMs: {str(e)}"
            logger.error(error_msg)
            scan_results["errors"].append(error_msg)

        try:
            # Scan AKS Clusters
            logger.info("Scanning AKS Clusters...")
            aks = self._scan_aks_clusters(window_days, resource_groups)
            scan_results["aks_clusters"] = aks
            logger.info(f"Found {len(aks)} AKS clusters")

        except Exception as e:
            error_msg = f"Error scanning AKS: {str(e)}"
            logger.error(error_msg)
            scan_results["errors"].append(error_msg)

        try:
            # Scan Storage Accounts
            logger.info("Scanning Storage Accounts...")
            storage = self._scan_storage_accounts(window_days, resource_groups)
            scan_results["storage_accounts"] = storage
            logger.info(f"Found {len(storage)} storage accounts")

        except Exception as e:
            error_msg = f"Error scanning storage: {str(e)}"
            logger.error(error_msg)
            scan_results["errors"].append(error_msg)

        logger.info("Azure scan completed")
        return scan_results

    def _scan_vms(self, window_days: int, resource_groups: Optional[List[str]] = None) -> List[Dict]:
        """Scan Azure VMs for metrics."""
        vms = []
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=window_days)

        try:
            if resource_groups:
                for rg in resource_groups:
                    vm_list = self.compute_client.virtual_machines.list(rg)
                    vms.extend(vm_list)
            else:
                # List all VMs in subscription
                vm_list = self.compute_client.virtual_machines.list_all()
                vms.extend(vm_list)

            results = []
            for vm in vms:
                try:
                    resource_id = vm.id
                    
                    # Get metrics from Azure Monitor
                    cpu_metrics = self._get_metric(resource_id, "Percentage CPU", start_time, end_time)
                    mem_metrics = self._get_metric(resource_id, "Available Memory Bytes", start_time, end_time)

                    result = {
                        "id": resource_id,
                        "name": vm.name,
                        "resource_group": vm.id.split("/resourceGroups/")[1].split("/")[0],
                        "resource_type": ResourceTypeEnum.VM.value,
                        "type": vm.type,
                        "location": vm.location,
                        "sku": vm.hardware_profile.vm_size if vm.hardware_profile else None,
                        "metrics": {
                            "cpu_percent": cpu_metrics,
                            "memory_bytes": mem_metrics,
                        },
                        "tags": vm.tags or {},
                    }
                    results.append(result)

                except Exception as e:
                    logger.warning(f"Error processing VM {vm.name}: {e}")

            return results

        except Exception as e:
            logger.error(f"Error listing VMs: {e}")
            return []

    def _scan_aks_clusters(self, window_days: int, resource_groups: Optional[List[str]] = None) -> List[Dict]:
        """Scan AKS clusters for pod metrics."""
        aks_clusters = []
        
        try:
            if resource_groups:
                for rg in resource_groups:
                    cluster_list = self.aks_client.managed_clusters.list_by_resource_group(rg)
                    aks_clusters.extend(cluster_list)
            else:
                cluster_list = self.aks_client.managed_clusters.list()
                aks_clusters.extend(cluster_list)

            results = []
            for cluster in aks_clusters:
                result = {
                    "id": cluster.id,
                    "name": cluster.name,
                    "resource_group": cluster.id.split("/resourceGroups/")[1].split("/")[0],
                    "resource_type": ResourceTypeEnum.AKS_POD.value,
                    "location": cluster.location,
                    "status": cluster.provisioning_state,
                    "node_count": len(cluster.agent_pool_profiles) if cluster.agent_pool_profiles else 0,
                    "tags": cluster.tags or {},
                }
                results.append(result)

            return results

        except Exception as e:
            logger.error(f"Error listing AKS clusters: {e}")
            return []

    def _scan_storage_accounts(self, window_days: int, resource_groups: Optional[List[str]] = None) -> List[Dict]:
        """Scan storage accounts."""
        storage_accounts = []
        
        try:
            if resource_groups:
                for rg in resource_groups:
                    storage_list = self.storage_client.storage_accounts.list_by_resource_group(rg)
                    storage_accounts.extend(storage_list)
            else:
                storage_list = self.storage_client.storage_accounts.list()
                storage_accounts.extend(storage_list)

            results = []
            for storage in storage_accounts:
                result = {
                    "id": storage.id,
                    "name": storage.name,
                    "resource_group": storage.id.split("/resourceGroups/")[1].split("/")[0],
                    "resource_type": ResourceTypeEnum.STORAGE.value,
                    "location": storage.location,
                    "sku": storage.sku.name if storage.sku else None,
                    "kind": storage.kind,
                    "tags": storage.tags or {},
                }
                results.append(result)

            return results

        except Exception as e:
            logger.error(f"Error listing storage accounts: {e}")
            return []

    def _get_metric(self, resource_id: str, metric_name: str, start_time: datetime, end_time: datetime) -> Dict:
        """
        Get metric from Azure Monitor.

        Args:
            resource_id: Azure resource ID
            metric_name: Name of the metric to fetch
            start_time: Start time for metric collection
            end_time: End time for metric collection

        Returns:
            Dictionary with metric statistics
        """
        try:
            query_granularity = "PT1M"  # 1 minute granularity
            
            metrics_data = self.metrics_client.query_resource(
                resource_id=resource_id,
                metric_names=[metric_name],
                granularity=query_granularity,
                start_time=start_time,
                end_time=end_time,
                interval=query_granularity,
            )

            if metrics_data.metrics and len(metrics_data.metrics) > 0:
                metric = metrics_data.metrics[0]
                if metric.timeseries and len(metric.timeseries) > 0:
                    data_points = metric.timeseries[0].data
                    values = [dp.average for dp in data_points if dp.average is not None]

                    if values:
                        return {
                            "average": sum(values) / len(values),
                            "min": min(values),
                            "max": max(values),
                            "count": len(values),
                        }

            return {"average": None, "min": None, "max": None, "count": 0}

        except Exception as e:
            logger.debug(f"Error fetching metric {metric_name}: {e}")
            return {"average": None, "min": None, "max": None, "count": 0}
