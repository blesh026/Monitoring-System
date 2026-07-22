import httpx
import time
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .database import SessionLocal
from . import model
from .notify import generate_ai_incident_report, send_email

scheduler = AsyncIOScheduler()

# ⏱️ 1. Granular Enterprise Timeouts
MONITOR_TIMEOUT = httpx.Timeout(
    timeout=None,      # Disable universal timeout to let granular blocks handle it
    connect=3.0,       # Max time allowed to establish initial socket connection
    read=5.0,          # Max time allowed to wait for data chunks
    write=3.0,         # Max time allowed to send data packets
    pool=2.0           # Max time allowed to wait for a free slot in the client pool
)

# ⚙️ 2. Global Defaults (Used when no AlertRule row exists)
DEFAULT_MAX_FAILURE = 2
DEFAULT_MAX_LATENCY = 2000.0


async def evaluate_alerts(db, service, current_check_is_online, current_response_time, raw_error_msg=""):
    """
    Evaluates current metrics against alert rules or system defaults.
    Prevents duplicate alert logs using status-based historical state checking
    and dispatches email/AI reports when thresholds are breached.
    """
    # 1. Fetch active alert rule (if one exists)
    rule = db.query(model.AlertRule).filter(
        model.AlertRule.service_id == service.id,
        model.AlertRule.enabled == True
    ).first()

    # Determine thresholds (use custom rule if present, else default)
    max_failure = rule.max_failure if (rule and rule.max_failure) else DEFAULT_MAX_FAILURE
    max_latency = rule.max_latency if (rule and rule.max_latency) else DEFAULT_MAX_LATENCY

    # 2. Get the latest logged alert to evaluate duplication state
    last_alert = db.query(model.Alert).filter(
        model.Alert.service_id == service.id
    ).order_by(model.Alert.created_at.desc()).first()

    # 3. Read recent check histories to compute consecutive failures
    recent_history = db.query(model.ServiceHistory).filter(
        model.ServiceHistory.service_id == service.id
    ).order_by(model.ServiceHistory.checked_at.desc()).limit(max_failure).all()

    consecutive_failures = sum(1 for h in recent_history if not h.is_online)

    new_alert = None

    # --- EVALUATE CRITERIA ---

    # Condition A: Total Outage ("down")
    if consecutive_failures >= max_failure:
        if last_alert and last_alert.alert_type == "down":
            return  # Suppress duplicate outage notifications
        
        new_alert = model.Alert(
            service_id=service.id,
            alert_type="down",
            severity="CRITICAL",
            message=f"🚨 CRITICAL: Service [{service.name}] is offline! Failed {consecutive_failures} consecutive checks.",
            created_at=datetime.utcnow()
        )
        db.add(new_alert)

    # Condition B: High Latency ("slow")
    elif current_response_time and max_latency and current_response_time > max_latency:
        if last_alert and last_alert.alert_type == "slow":
            return  # Suppress duplicate slow-response notifications
            
        new_alert = model.Alert(
            service_id=service.id,
            alert_type="slow",
            severity="WARNING",
            message=f"⚠️ WARNING: Service [{service.name}] latency ({current_response_time}ms) exceeded threshold of {max_latency}ms.",
            created_at=datetime.utcnow()
        )
        db.add(new_alert)

    # Condition C: Service Recovery ("resolved")
    elif current_check_is_online and last_alert and last_alert.alert_type in ["down", "slow"]:
        new_alert = model.Alert(
            service_id=service.id,
            alert_type="resolved",
            severity="INFO",
            message=f"✅ RESOLVED: Service [{service.name}] has returned to healthy normal operational standards.",
            created_at=datetime.utcnow()
        )
        db.add(new_alert)

    # --- EMAIL & AI DISPATCH ENGINE ---
    if new_alert:
        print(f"\n📧 ALERT DISPATCHED: {new_alert.message}\n")
        
        owner_email = service.owner.email if service.owner else None

        if owner_email and new_alert.alert_type != "resolved":
            # Generate Gemini AI-enriched incident report
            ai_body = await generate_ai_incident_report(
                service_name=service.name,
                url=service.Url,
                alert_type=new_alert.alert_type,
                raw_message=new_alert.message,
                error_details=raw_error_msg
            )
            
            send_email(
                to_email=owner_email,
                subject=f"[{new_alert.severity}] Incident Report: {service.name}",
                body=ai_body
            )
        elif owner_email and new_alert.alert_type == "resolved":
            # Standard clean recovery message
            send_email(
                to_email=owner_email,
                subject=f"[INFO] Resolved: {service.name}",
                body=new_alert.message
            )


async def check_all_services():
    print("\n⏰ Background clock triggered! Running database check...")
    db = SessionLocal()
    
    try:
        services = db.query(model.Services).all()
        if not services:
            print("📭 No services found in the database to check.")
            return

        async with httpx.AsyncClient(timeout=MONITOR_TIMEOUT) as client:
            for service in services:
                current_time = datetime.utcnow()
                service.last_checked = current_time
                
                history_entry = model.ServiceHistory(
                    service_id=service.id,
                    checked_at=current_time
                )
                
                url = service.Url if service.Url.startswith(("http://", "https://")) else f"https://{service.Url}"
                start_clock = time.perf_counter()
                
                is_online = False
                latency = None
                raw_error = ""

                try:
                    # 🚀 HTTP Network Call
                    response = await client.get(url)
                    response.raise_for_status()
                    
                    # 🎉 SUCCESS FLOW (2xx Status Codes)
                    elapsed_ms = (time.perf_counter() - start_clock) * 1000
                    final_latency = round(elapsed_ms, 2)

                    is_online = True
                    latency = final_latency

                    service.status = "Online"
                    service.last_response_time = final_latency
                    history_entry.response_time = final_latency
                    history_entry.status_code = response.status_code
                    history_entry.is_online = True
                    
                    print(f"✅ [ID {service.id}] {service.name} is ONLINE! ({final_latency}ms)")

                except httpx.HTTPStatusError as status_err:
                    # ⚠️ CATCHES 4xx/5xx HTTP ERRORS
                    elapsed_ms = (time.perf_counter() - start_clock) * 1000
                    final_latency = round(elapsed_ms, 2)

                    is_online = False
                    latency = final_latency
                    raw_error = f"HTTP Error Status: {status_err.response.status_code}"

                    service.status = "Unstable"
                    service.last_response_time = final_latency
                    history_entry.response_time = final_latency
                    history_entry.status_code = status_err.response.status_code
                    history_entry.is_online = False
                    history_entry.error_message = raw_error
                    
                    print(f"⚠️ [ID {service.id}] {service.name} returned status {status_err.response.status_code} ({final_latency}ms)")

                except httpx.RequestError as req_err:
                    # ❌ CATCHES NETWORK ERRORS (Timeouts, DNS Failures, Connection Refused)
                    elapsed_ms = (time.perf_counter() - start_clock) * 1000
                    final_latency = round(elapsed_ms, 2)

                    is_online = False
                    latency = final_latency

                    error_type = type(req_err).__name__
                    raw_error = f"Network Failure: {error_type}"

                    service.status = "Offline"
                    service.last_response_time = final_latency
                    history_entry.response_time = final_latency
                    history_entry.status_code = None
                    history_entry.is_online = False
                    history_entry.error_message = raw_error
                    
                    print(f"❌ [ID {service.id}] {service.name} is completely DOWN! Error: {error_type} ({final_latency}ms)")
                
                # Add check entry to history
                db.add(history_entry)
                
                # Flush the record to DB session so evaluate_alerts can accurately read history logs
                db.flush()
                
                # Run automated alert evaluation
                await evaluate_alerts(db, service, is_online, latency, raw_error_msg=raw_error)
            
            db.commit()
            print("💾 Database successfully synchronized with itemized status logs!")
            
    except Exception as e:
        print(f"❌ Unexpected Global Monitor Error: {e}")
        db.rollback()
    finally:
        db.close()


def start_monitoring_clock():
    scheduler.add_job(check_all_services, 'interval', seconds=30)
    scheduler.start()
    print("🚀 Background Uptime Monitor initialized and ticking with itemized timeouts!")