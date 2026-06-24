# web/monitor.py
import httpx
import time
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .database import SessionLocal
from . import model

scheduler = AsyncIOScheduler()

# ⏱️ 1. Define granular enterprise timeouts
MONITOR_TIMEOUT = httpx.Timeout(
    timeout=None,      # Disable universal timeout to let granular blocks handle it
    connect=3.0,       # Max time allowed to establish the initial socket connection
    read=5.0,          # Max time allowed to wait for the server to transmit data chunks
    write=3.0,         # Max time allowed to send data packets to the server
    pool=2.0           # Max time allowed to wait for a free slot in the client pool
)

async def check_all_services():
    print("\n Background clock triggered! Running database check...")
    db = SessionLocal()
    
    try:
        services = db.query(model.Services).all()
        if not services:
            print("📭 No services found in the database to check.")
            return

        # Pass our custom granular timeouts directly into the client configuration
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

                try:
                    # 🚀 Perform the HTTP network call
                    response = await client.get(url)
                    
                    # 💥 2. If the status is 4xx or 5xx, this explicitly raises an HTTPStatusError
                    response.raise_for_status()
                    
                    # 🎉 SUCCESS FLOW (Only runs if status is 2xx)
                    elapsed_ms = (time.perf_counter() - start_clock) * 1000
                    final_latency = round(elapsed_ms, 2)

                    service.status = "Online"
                    service.last_response_time = final_latency
                    history_entry.response_time = final_latency
                    history_entry.status_code = response.status_code
                    history_entry.is_online = True
                    
                    print(f"✅ [ID {service.id}] {service.name} is ONLINE! ({final_latency}ms)")

                except httpx.HTTPStatusError as status_err:
                    # ⚠️ 3. CATCHES 4xx/5xx ERRORS (The server responded, but returned an error page)
                    elapsed_ms = (time.perf_counter() - start_clock) * 1000
                    final_latency = round(elapsed_ms, 2)

                    service.status = "Unstable"
                    service.last_response_time = final_latency
                    history_entry.response_time = final_latency
                    history_entry.status_code = status_err.response.status_code
                    history_entry.is_online = False
                    history_entry.error_message = f"HTTP Error Status: {status_err.response.status_code}"
                    
                    print(f"⚠️ [ID {service.id}] {service.name} returned status {status_err.response.status_code} ({final_latency}ms)")

                except httpx.RequestError as req_err:
                    # ❌ 4. CATCHES NETWORK-LEVEL ERRORS (ConnectTimeouts, ReadTimeouts, DNS failures)
                    elapsed_ms = (time.perf_counter() - start_clock) * 1000
                    final_latency = round(elapsed_ms, 2)

                    # Extract the exact underlying error class name (e.g., ConnectTimeout)
                    error_type = type(req_err).__name__

                    service.status = "Offline"
                    service.last_response_time = final_latency
                    history_entry.response_time = final_latency
                    history_entry.status_code = None
                    history_entry.is_online = False
                    history_entry.error_message = f"Network Failure: {error_type}"
                    
                    print(f"❌ [ID {service.id}] {service.name} is completely DOWN! Error: {error_type} ({final_latency}ms)")
                
                db.add(history_entry)
            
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