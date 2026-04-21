"""Recommendation engine for resource optimization."""

from typing import Dict, List, Optional
import logging

from data.logger import LoggerSetup
from config.config_loader import get_config

logger = LoggerSetup.get_logger(__name__)


class RightSizingRecommender:
    """Generate rightsizing recommendations based on resource classification."""

    def __init__(self):
        """Initialize recommender."""
        self.config = get_config()
        self.cost_config = self.config.get_cost_config()
        self.preferences = self.config.get_preferences_config()

    def recommend(self, classification_result: Dict, resource_info: Dict) -> Optional[Dict]:
        """
        Generate rightsizing recommendation.

        Args:
            classification_result: Result from ThresholdDetector.classify_resource()
            resource_info: Resource metadata

        Returns:
            Recommendation dict or None if no action needed
        """
        classification = classification_result.get("classification")

        if classification == "over_provisioned":
            return self._recommend_downsize(classification_result, resource_info)

        elif classification == "under_provisioned":
            return self._recommend_upsize(classification_result, resource_info)

        else:
            return {
                "action": "no_action",
                "reason": "Resource is optimally utilized",
                "confidence": classification_result.get("confidence", 0),
            }

    def _recommend_downsize(self, classification_result: Dict, resource_info: Dict) -> Dict:
        """
        Generate downsize recommendation for over-provisioned resource.

        Args:
            classification_result: Classification result
            resource_info: Resource information

        Returns:
            Recommendation dict
        """
        current_sku = resource_info.get("sku", "Unknown")
        avg_cpu = classification_result.get("metrics", {}).get("avg_cpu", 0)
        confidence = classification_result.get("confidence", 0)

        # Mock SKU downsize (will integrate with actual Azure pricing API in next phase)
        recommended_sku = self._calculate_recommended_sku(current_sku, avg_cpu, "downsize")

        # Mock cost calculation
        monthly_savings = self._estimate_cost_savings(current_sku, recommended_sku)
        performance_risk = self._assess_performance_risk("downsize", avg_cpu, confidence)

        recommendation = {
            "action": "downsize",
            "current_sku": current_sku,
            "recommended_sku": recommended_sku,
            "monthly_cost_savings": monthly_savings,
            "annual_savings": monthly_savings * 12,
            "performance_risk_score": performance_risk,
            "confidence": confidence,
            "triggers": {
                "cost": monthly_savings,
                "performance": performance_risk,
            },
        }

        logger.info(f"Recommendation: Downsize {resource_info.get('name')} to save ${monthly_savings:.2f}/mo")
        return recommendation

    def _recommend_upsize(self, classification_result: Dict, resource_info: Dict) -> Dict:
        """
        Generate upsize recommendation for under-provisioned resource.

        Args:
            classification_result: Classification result
            resource_info: Resource information

        Returns:
            Recommendation dict
        """
        current_sku = resource_info.get("sku", "Unknown")
        peak_cpu = classification_result.get("metrics", {}).get("peak_cpu", 80)
        confidence = classification_result.get("confidence", 0)

        recommended_sku = self._calculate_recommended_sku(current_sku, peak_cpu, "upsize")

        # Mock cost calculation (upsize increases cost)
        monthly_cost_increase = self._estimate_cost_increase(current_sku, recommended_sku)
        performance_gain = self._assess_performance_gain("upsize", peak_cpu)

        recommendation = {
            "action": "upsize",
            "current_sku": current_sku,
            "recommended_sku": recommended_sku,
            "monthly_cost_increase": monthly_cost_increase,
            "annual_cost_increase": monthly_cost_increase * 12,
            "performance_gain_score": performance_gain,
            "confidence": confidence,
            "triggers": {
                "cost": monthly_cost_increase,
                "performance": performance_gain,
            },
        }

        logger.info(f"Recommendation: Upsize {resource_info.get('name')} for performance")
        return recommendation

    def _calculate_recommended_sku(self, current_sku: str, utilization: float, direction: str) -> str:
        """
        Calculate recommended SKU based on current SKU and utilization.

        Args:
            current_sku: Current resource SKU
            utilization: Current utilization percentage
            direction: "upsize" or "downsize"

        Returns:
            Recommended SKU (mock for now)
        """
        # This is a mock implementation
        # In Phase 2, this will integrate with Azure SKU recommendations API
        
        sku_map = {
            "Standard_D2s_v3": {"downsize": "Standard_B2s", "upsize": "Standard_D4s_v3"},
            "Standard_D4s_v3": {"downsize": "Standard_D2s_v3", "upsize": "Standard_D8s_v3"},
            "Standard_D8s_v3": {"downsize": "Standard_D4s_v3", "upsize": "Standard_E8s_v3"},
        }

        if current_sku in sku_map:
            return sku_map[current_sku].get(direction, current_sku)

        return current_sku

    def _estimate_cost_savings(self, current_sku: str, recommended_sku: str) -> float:
        """
        Estimate monthly cost savings.

        Args:
            current_sku: Current SKU
            recommended_sku: Recommended SKU

        Returns:
            Estimated monthly savings in USD (mock)
        """
        # This is a mock calculation
        # In Phase 2, integrate with Azure Pricing API
        
        sku_costs = {
            "Standard_B2s": 50,
            "Standard_D2s_v3": 100,
            "Standard_D4s_v3": 200,
            "Standard_D8s_v3": 400,
            "Standard_E8s_v3": 600,
        }

        current_cost = sku_costs.get(current_sku, 100)
        recommended_cost = sku_costs.get(recommended_sku, 100)

        savings = max(0, current_cost - recommended_cost)
        return savings

    def _estimate_cost_increase(self, current_sku: str, recommended_sku: str) -> float:
        """
        Estimate monthly cost increase for upsizing.

        Args:
            current_sku: Current SKU
            recommended_sku: Recommended SKU

        Returns:
            Estimated monthly cost increase in USD (mock)
        """
        return max(0, self._estimate_cost_savings(recommended_sku, current_sku))

    def _assess_performance_risk(self, action: str, utilization: float, confidence: float = 0.8) -> float:
        """
        Assess performance risk of recommendation (0-1 scale).

        Args:
            action: "downsize" or "upsize"
            utilization: Current utilization percentage
            confidence: Classification confidence

        Returns:
            Performance risk score (0-1)
        """
        if action == "downsize":
            # Higher risk if utilization is high and confidence is low
            risk = (utilization / 100) * (1 - confidence)
            return min(0.95, max(0.05, risk))
        else:
            # Upsize has low risk
            return 0.05

    def _assess_performance_gain(self, action: str, utilization: float) -> float:
        """
        Assess performance gain of recommendation (0-1 scale).

        Args:
            action: "downsize" or "upsize"
            utilization: Current utilization percentage

        Returns:
            Performance gain score (0-1)
        """
        if action == "upsize":
            # Gain proportional to current utilization
            gain = (utilization - 70) / 30 if utilization > 70 else 0.1
            return min(0.95, max(0.05, gain))
        else:
            return 0.05
