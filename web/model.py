from sqlalchemy import TIMESTAMP, Column, String,Integer,Boolean, text, ForeignKey,DateTime,Float
from sqlalchemy.sql.expression import null
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime,timezone
 

class User(Base):
    __tablename__="users"
    id = Column(Integer, primary_key=True, nullable=False)
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    creat_time = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))
    services = relationship("Services", back_populates="owner", cascade="all, delete-orphan")

class Services(Base):
    __tablename__="services"
    id = Column(Integer,nullable=False,primary_key=True)
    name=Column(String,nullable=False,unique=True)
    description=Column(String)
    Url = Column(String, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    owner = relationship("User", back_populates="services")
    status = Column(String, default="Unknown", nullable=False)
    last_checked = Column(DateTime, default=datetime.now(timezone.utc), nullable=False)
    last_response_time = Column(Float, nullable=True)
    history = relationship("ServiceHistory", back_populates="service", cascade="all, delete-orphan")

    alert_rules = relationship("AlertRule", back_populates="service", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="service", cascade="all, delete-orphan")


class ServiceHistory(Base):
    __tablename__ = "service_history"
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    status_code = Column(Integer, nullable=True)
    is_online = Column(Boolean, default=True, nullable=False)
    checked_at = Column(DateTime, default=datetime.now(timezone.utc), nullable=False)
    error_message = Column(String, nullable=True)
    response_time = Column(Float, nullable=True)

    service = relationship("Services", back_populates="history")


class AlertRule(Base):
    __tablename__ = "alert_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    max_latency = Column(Float, nullable=True)       # Max response time allowed in ms
    max_failure = Column(Integer, default=3, nullable=False) # Number of consecutive failures allowed
    enabled = Column(Boolean, default=True, nullable=False)

    # Relationships
    service = relationship("Services", back_populates="alert_rules")


class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(Integer, ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    alert_type = Column(String, nullable=False)      # e.g., "down" or "slow"
    message = Column(String, nullable=False)
    severity = Column(String, nullable=False)        # e.g., "WARNING" or "CRITICAL"
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    service = relationship("Services", back_populates="alerts")