"""ML-based threshold detection for resource classification."""

from typing import Dict, List, Tuple
import numpy as np
from sklearn.ensemble import IsolationForest
from prophet import Prophet
import pandas as pd
import logging

from data.logger import LoggerSetup
from config.config_loader import get_config

logger = LoggerSetup.get_logger(__name__)


class ThresholdDetector:
    """Detect thresholds and classify resources using ML."""

    def __init__(self):
        """Initialize threshold detector."""
        self.config = get_config()
        self.thresholds_config = self.config.get_thresholds_config()
        self.use_ml = self.thresholds_config.get("use_ml_threshold", True)
        self.fallback = self.thresholds_config.get("fallback", {})

    def classify_resource(
        self,
        resource_id: str,
        resource_name: str,
        metrics_history: List[Dict]
    ) -> Dict:
        """
        Classify resource as over/under/optimally provisioned.

        Args:
            resource_id: Resource identifier
            resource_name: Resource name
            metrics_history: List of metric data points

        Returns:
            Classification result
        """
        if not metrics_history:
            return {
                "resource_id": resource_id,
                "resource_name": resource_name,
                "classification": "unknown",
                "reason": "No metrics data available",
                "confidence": 0.0,
            }

        # Extract CPU metrics
        cpu_values = [m.get("cpu_percent") for m in metrics_history if m.get("cpu_percent") is not None]
        memory_values = [m.get("memory_percent") for m in metrics_history if m.get("memory_percent") is not None]

        if not cpu_values:
            return {
                "resource_id": resource_id,
                "resource_name": resource_name,
                "classification": "unknown",
                "reason": "No CPU metrics available",
                "confidence": 0.0,
            }

        # Calculate statistics
        avg_cpu = np.mean(cpu_values)
        peak_cpu = np.max(cpu_values)
        p95_cpu = np.percentile(cpu_values, 95)
        p25_cpu = np.percentile(cpu_values, 25)

        avg_memory = np.mean(memory_values) if memory_values else None
        peak_memory = np.max(memory_values) if memory_values else None

        # Detect anomalies
        anomaly_count = self._count_anomalies(cpu_values)

        # ML-based threshold detection
        if self.use_ml:
            threshold = self._calculate_ml_threshold(cpu_values)
        else:
            threshold = self.fallback.get("cpu_over_provisioned", 30)

        # Classification logic
        if avg_cpu < threshold:
            classification = "over_provisioned"
            reason = f"Low utilization (Avg: {avg_cpu:.1f}%, Threshold: {threshold:.1f}%)"
            confidence = min(0.95, 1.0 - (avg_cpu / threshold) if threshold > 0 else 0.5)

        elif peak_cpu > 85 or (avg_cpu > 75 and anomaly_count > 0):
            classification = "under_provisioned"
            reason = f"High utilization (Peak: {peak_cpu:.1f}%, Avg: {avg_cpu:.1f}%)"
            confidence = min(0.95, (peak_cpu - 75) / 25) if peak_cpu > 75 else 0.7

        else:
            classification = "optimally_utilized"
            reason = f"Healthy utilization pattern (Avg: {avg_cpu:.1f}%)"
            confidence = 0.85

        return {
            "resource_id": resource_id,
            "resource_name": resource_name,
            "classification": classification,
            "reason": reason,
            "confidence": confidence,
            "metrics": {
                "avg_cpu": avg_cpu,
                "peak_cpu": peak_cpu,
                "p95_cpu": p95_cpu,
                "p25_cpu": p25_cpu,
                "avg_memory": avg_memory,
                "peak_memory": peak_memory,
                "anomaly_count": anomaly_count,
            },
        }

    def _calculate_ml_threshold(self, values: List[float]) -> float:
        """
        Calculate optimal threshold using statistical methods.

        Args:
            values: List of metric values

        Returns:
            Calculated threshold
        """
        try:
            # Use 25th percentile as over-provisioning threshold
            p25 = np.percentile(values, 25)
            # Use standard deviation for adjustment
            std_dev = np.std(values)
            
            # Threshold = p25 - 0.5*std_dev (more conservative)
            threshold = max(10, p25 - (0.5 * std_dev))
            
            logger.debug(f"ML Threshold calculated: {threshold:.1f}%")
            return threshold

        except Exception as e:
            logger.warning(f"Error calculating ML threshold: {e}, using fallback")
            return self.fallback.get("cpu_over_provisioned", 30)

    def _count_anomalies(self, values: List[float]) -> int:
        """
        Detect anomalies using Isolation Forest.

        Args:
            values: List of metric values

        Returns:
            Count of anomalies detected
        """
        try:
            if len(values) < 10:
                return 0

            X = np.array(values).reshape(-1, 1)
            iso_forest = IsolationForest(contamination=0.1, random_state=42)
            predictions = iso_forest.fit_predict(X)
            
            anomaly_count = (predictions == -1).sum()
            logger.debug(f"Anomalies detected: {anomaly_count}")
            
            return int(anomaly_count)

        except Exception as e:
            logger.debug(f"Error detecting anomalies: {e}")
            return 0


class AnomalyDetector:
    """Detect unusual patterns in metrics."""

    def __init__(self):
        """Initialize anomaly detector."""
        self.config = get_config()
        self.anomaly_config = self.config.get_anomaly_detection_config()

    def detect_anomalies(self, metrics_history: List[Dict]) -> Dict:
        """
        Detect anomalies in metrics.

        Args:
            metrics_history: List of metric data points

        Returns:
            Anomaly detection results
        """
        cpu_values = [m.get("cpu_percent") for m in metrics_history if m.get("cpu_percent") is not None]

        if not cpu_values or len(cpu_values) < 10:
            return {
                "has_anomaly": False,
                "anomaly_count": 0,
                "anomaly_indices": [],
            }

        try:
            X = np.array(cpu_values).reshape(-1, 1)
            contamination = self.anomaly_config.get("contamination", 0.1)
            iso_forest = IsolationForest(contamination=contamination, random_state=42)
            predictions = iso_forest.fit_predict(X)
            anomaly_indices = [i for i, pred in enumerate(predictions) if pred == -1]

            return {
                "has_anomaly": len(anomaly_indices) > 0,
                "anomaly_count": len(anomaly_indices),
                "anomaly_indices": anomaly_indices,
            }

        except Exception as e:
            logger.warning(f"Error in anomaly detection: {e}")
            return {
                "has_anomaly": False,
                "anomaly_count": 0,
                "anomaly_indices": [],
            }


class SeasonalityAnalyzer:
    """Analyze seasonality and trends in metrics."""

    def __init__(self):
        """Initialize seasonality analyzer."""
        self.config = get_config()
        self.seasonality_config = self.config.get_seasonality_config()

    def analyze_seasonality(self, metrics_history: List[Dict]) -> Dict:
        """
        Analyze seasonal patterns in metrics.

        Args:
            metrics_history: List of metric data points with timestamps

        Returns:
            Seasonality analysis results
        """
        if not metrics_history or len(metrics_history) < 50:
            return {
                "has_seasonality": False,
                "pattern": None,
            }

        try:
            # Prepare data for Prophet
            df = pd.DataFrame({
                "ds": pd.to_datetime([m.get("timestamp") for m in metrics_history]),
                "y": [m.get("cpu_percent", 0) for m in metrics_history],
            })

            # Remove duplicates and sort
            df = df.drop_duplicates(subset=["ds"]).sort_values("ds")

            if len(df) < 50:
                return {
                    "has_seasonality": False,
                    "pattern": None,
                }

            # Fit Prophet model
            model = Prophet(
                yearly_seasonality=False,
                weekly_seasonality=True,
                daily_seasonality=False,
                interval_width=0.95,
            )
            model.fit(df)

            # Detect if there's a significant seasonal component
            seasonal_component = model.seasonalities.get("weekly", {})

            return {
                "has_seasonality": bool(seasonal_component),
                "pattern": "weekly" if seasonal_component else None,
                "trend": "increasing" if df["y"].iloc[-1] > df["y"].iloc[0] else "stable",
            }

        except Exception as e:
            logger.debug(f"Error in seasonality analysis: {e}")
            return {
                "has_seasonality": False,
                "pattern": None,
            }
