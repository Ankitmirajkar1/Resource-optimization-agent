"""Database models for the Resource Optimization Agent."""

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import (
    Column,
    DateTime,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    create_engine,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()


class ResourceTypeEnum(str, Enum):
    """Resource type enumeration."""

    VM = "vm"
    AKS_POD = "aks_pod"
    STORAGE = "storage"
    DATABASE = "database"


class ClassificationEnum(str, Enum):
    """Resource classification enumeration."""

    OVER_PROVISIONED = "over_provisioned"
    UNDER_PROVISIONED = "under_provisioned"
    OPTIMALLY_UTILIZED = "optimally_utilized"


class RecommendationActionEnum(str, Enum):
    """Recommendation action enumeration."""

    DOWNSIZE = "downsize"
    UPSIZE = "upsize"
    ADJUST_AUTO_SCALING = "adjust_auto_scaling"
    NO_ACTION = "no_action"
    ENABLE_AUTO_SCALING = "enable_auto_scaling"


class ApprovalPriorityEnum(str, Enum):
    """User approval priority."""

    COST = "cost"
    PERFORMANCE = "performance"
    BALANCED = "balanced"


class ApprovalStatusEnum(str, Enum):
    """Approval status."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SKIPPED = "skipped"


class Resource(Base):
    """Resource model (VM, AKS Pod, Storage, etc.)."""

    __tablename__ = "resources"

    id = Column(String(255), primary_key=True)
    name = Column(String(255), nullable=False)
    resource_type = Column(SQLEnum(ResourceTypeEnum), nullable=False)
    resource_group = Column(String(255), nullable=False)
    subscription_id = Column(String(255), nullable=False)
    region = Column(String(100), nullable=False)
    
    # Resource-specific details
    sku = Column(String(255), nullable=True)
    current_size = Column(String(255), nullable=True)
    
    # Metadata
    tags = Column(JSON, nullable=True, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    metrics = relationship("Metric", back_populates="resource", cascade="all, delete-orphan")
    classifications = relationship("Classification", back_populates="resource", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="resource", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Resource {self.id} ({self.resource_type.value})>"


class Metric(Base):
    """Metrics model (time-series data)."""

    __tablename__ = "metrics"

    id = Column(Integer, primary_key=True)
    resource_id = Column(String(255), ForeignKey("resources.id"), nullable=False)
    
    # Metric values
    cpu_percent = Column(Float, nullable=True)
    memory_gb = Column(Float, nullable=True)
    memory_percent = Column(Float, nullable=True)
    disk_gb = Column(Float, nullable=True)
    network_inbound_mbps = Column(Float, nullable=True)
    network_outbound_mbps = Column(Float, nullable=True)
    
    # Additional metrics
    scaling_event_count = Column(Integer, nullable=True, default=0)
    raw_metrics = Column(JSON, nullable=True)  # Store additional metrics
    
    # Timestamp
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    resource = relationship("Resource", back_populates="metrics")

    def __repr__(self):
        return f"<Metric {self.resource_id} at {self.timestamp}>"


class Classification(Base):
    """Resource classification result."""

    __tablename__ = "classifications"

    id = Column(Integer, primary_key=True)
    resource_id = Column(String(255), ForeignKey("resources.id"), nullable=False)
    
    # Classification result
    classification = Column(SQLEnum(ClassificationEnum), nullable=False)
    reason = Column(String(500), nullable=True)
    
    # Metrics used for classification
    avg_cpu_percent = Column(Float, nullable=True)
    peak_cpu_percent = Column(Float, nullable=True)
    avg_memory_percent = Column(Float, nullable=True)
    peak_memory_percent = Column(Float, nullable=True)
    
    # Anomalies detected
    anomaly_count = Column(Integer, nullable=True, default=0)
    has_anomaly = Column(Integer, nullable=True, default=0)  # Boolean as int
    
    # Seasonality pattern
    seasonal_pattern = Column(JSON, nullable=True)
    
    # Scan details
    scan_window_days = Column(Integer, nullable=True)
    analysis_timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    resource = relationship("Resource", back_populates="classifications")
    recommendation = relationship("Recommendation", back_populates="classification", uselist=False)

    def __repr__(self):
        return f"<Classification {self.resource_id}: {self.classification.value}>"


class Recommendation(Base):
    """Optimization recommendation."""

    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True)
    resource_id = Column(String(255), ForeignKey("resources.id"), nullable=False)
    classification_id = Column(Integer, ForeignKey("classifications.id"), nullable=False)
    
    # Recommendation details
    action = Column(SQLEnum(RecommendationActionEnum), nullable=False)
    current_sku = Column(String(255), nullable=True)
    recommended_sku = Column(String(255), nullable=True)
    
    # Cost & Performance metrics
    monthly_cost_savings = Column(Float, nullable=True, default=0)
    annual_savings = Column(Float, nullable=True, default=0)
    performance_risk_score = Column(Float, nullable=True)  # 0-1
    
    # Triggers
    cost_trigger = Column(Float, nullable=True)
    performance_trigger = Column(Float, nullable=True)
    
    # Recommendation confidence
    confidence_score = Column(Float, nullable=True)  # 0-1
    
    # Metadata
    generated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    resource = relationship("Resource", back_populates="recommendations")
    classification = relationship("Classification", back_populates="recommendation")
    approval = relationship("Approval", back_populates="recommendation", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Recommendation {self.id}: {self.action.value}>"


class Approval(Base):
    """User approval decision."""

    __tablename__ = "approvals"

    id = Column(Integer, primary_key=True)
    recommendation_id = Column(Integer, ForeignKey("recommendations.id"), nullable=False)
    
    # User decision
    status = Column(SQLEnum(ApprovalStatusEnum), nullable=False, default=ApprovalStatusEnum.PENDING)
    priority_chosen = Column(SQLEnum(ApprovalPriorityEnum), nullable=True)
    
    # User info
    approved_by = Column(String(255), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)
    notes = Column(String(500), nullable=True)
    
    # Relationships
    recommendation = relationship("Recommendation", back_populates="approval")

    def __repr__(self):
        return f"<Approval {self.id}: {self.status.value}>"


class AuditLog(Base):
    """Audit trail for all system actions."""

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    
    # Action details
    action = Column(String(255), nullable=False)
    entity_type = Column(String(100), nullable=False)
    entity_id = Column(String(255), nullable=True)
    
    # Changes
    old_value = Column(JSON, nullable=True)
    new_value = Column(JSON, nullable=True)
    
    # User & System info
    user = Column(String(255), nullable=True, default="system")
    status = Column(String(50), nullable=False, default="success")
    error_message = Column(String(500), nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<AuditLog {self.id}: {self.action}>"


class PricingCache(Base):
    """Cache for Azure pricing data to reduce API calls."""

    __tablename__ = "pricing_cache"

    id = Column(Integer, primary_key=True)
    sku_name = Column(String(255), nullable=False, unique=True)
    region = Column(String(100), nullable=False)
    
    # Pricing data
    price_per_hour = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False, default="USD")
    
    # Metadata
    cached_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)

    def __repr__(self):
        return f"<PricingCache {self.sku_name}: ${self.price_per_hour}/hr>"


class DatabaseManager:
    """Database connection and session management."""

    def __init__(self, db_url: str = "sqlite:///./data/metrics.db"):
        """
        Initialize database manager.

        Args:
            db_url: Database connection URL
        """
        self.db_url = db_url
        self.engine = create_engine(db_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def init_db(self):
        """Create all tables."""
        Base.metadata.create_all(self.engine)

    def drop_all(self):
        """Drop all tables (for testing)."""
        Base.metadata.drop_all(self.engine)

    def get_session(self):
        """Get a new database session."""
        return self.SessionLocal()

    def close(self):
        """Close database connection."""
        self.engine.dispose()
