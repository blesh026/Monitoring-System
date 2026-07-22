# LAYER:-2

## APSchedular

its is kind of advanced clock system that runs the function(that we have given) in a scheduled loop 
there are four core parts of it :- 

* **Trigger** --> This the clock condition at which the schedular get triggered.
* **job store**--> Place where the job or function are stored
* **schedular**--> The Boss, How main work is to fetch the job from the store and give that to exceutor
* **Exceutor-**-> It take the job from the schedular and run it on the empty thread(it no always creates a new thread it see if there is any empty
                  thread which is not in use and then use it )

### ADVANCE TRIGGERS               
* **Master** cros:--APScheduler's cron trigger mimics Linux's crontab but accepts readable keyword arguments
                Runs on the 1st and 15th of every month, at 2:30 AM and 5:30 AM
                scheduler.add_job(my_task, 'cron', day='1,15', hour='2,5', minute=30)

* **Jitter**:--> This for handling the thousands of query in efficient way so that the server do not crash
                ex: lets you have 10000 customers and you need to check that is there subscription is valid or not the quering the
                 10000 request to the database all at onces your db may get overwhelmed by the request so as to diverse these query you add a jitter=(120) itwill is distribute your 10000 query for 120 seconds span mean 10000/120 =? 

* **misfire_grace_time**:-->Suppose a job is scheduled for 4:00 PM, but your server crashes at 3:55 PM and doesn't turn back on until 4:05 PM. By default, APScheduler might consider that job "missed" and skip it.
                                       Giving a job a misfire_grace_time=300 (5 minutes) tells the scheduler: "If you wake up late, but it’s
               within 5 minutes of the original schedule, run it anyway!"

* **coalesce**:-->If your server was turned off for 3 hours, a job meant to run every 15 minutes would have missed 12 runs. When the server turns back on, do you want it to run 12 times in a row instantly
               coalesce=True: Combines all 12 missed runs into one single execution (highly recommended for operations like data syncing)
               coalesce=False: Forces the system to run the function 12 times back-to-back.


## HTTPX:
In simple terms, think of it as a web browser for your Python code. If your application needs to talk to the outside world—like fetching data from a weather API, sending a webhook to Discord, or scraping a webpage—you use HTTPX to make that connection.
                
* It Supports Both Sync and Async:-->HTTPX allows you to use await httpx.AsyncClient(), meaning your application can trigger 50 API requests at the same time without blocking your server

* Built in support of http/2-->which allows your app to send multiple requests over a single connection simultaneously

* Strict, Safe Timeouts-->if you don't manually set a timeout and the external website goes down, your code will sit there waiting forever, hanging your entire server. HTTPX is defensive: it turns on reasonable timeouts by default so your app never freezes indefinitely.

Some Important point form this conscept:
* **AsyncClient**-->When making asynchronous HTTP requests, you should avoid creating a new client for every single request.Creating a client requires setting up a connection pool. If you open and close a client every time you make a GET request, you waste system resources. Instead, use an AsyncClient context manager, or instantiate a single client when your app starts and reuse it across your routes.

* **Timeout**--> HTTPX defaults to a strict 5-second timeout across the board. If the target server takes 5.1 seconds to respond, HTTPX drops the connection.
  * **connect**: The maximum time allowed to establish a network connection with the server. Keep this low (e.g., 2.0 seconds) so your app doesn't hang on dead servers.
  * **read**: The maximum time allowed to wait for a chunk of data to arrive once the connection is open. If you are downloading large files or calling slow analytical endpoints, bump this higher.
  * **write**: The maximum time allowed to upload data to the server (relevant for big POST file uploads).
  * **pool**: The maximum time allowed to wait for a free connection slot from your client's internal connection pool

                                    custom_timeout = httpx.Timeout(10.0, connect=2.0, read=5.0)

* **Exception**-->
                
  * **httpx.RequestError**: The parent of all network level bugs (e.g., timeouts, DNS resolution failure, server refused connection).
  * **httpx.HTTPStatusError**: Triggered only when you explicitly call response.raise_for_status() and the server responds with a failure code like 404 Not Found or 500 Internal Server.
  * **httpx.HTTPError**: The grand parent of all HTTPX exceptions. Catching this catches everything.

                try:
                 response = await client.get("https://govind.com")

                 response.raise_for_status()

                 except httpx.RequestError as exc:
                  # Catches timeouts, bad DNS, etc.
                  print(f"Network error: {exc}")
                 except httpx.HTTPStatusError as exc:
                  # Catches 404, 500, 502, etc.
                  print(f"Server replied with error: {exc.response.status_code}")
                 except httpx.HTTPError as exc:
                  # The ultimate safety net: Catches any weird HTTPX error 
                  # that didn't fit into the two buckets above.
                  print(f"An unexpected HTTPX error occurred: {exc}")
                  
### Code Explanation :


                       
* **async with httpx.AsyncClient(timeout=MONITOR_TIMEOUT) as client**: 
This line initializes a centralized, asynchronous HTTP client session using the httpx library to manage all outgoing network requests within this monitoring cycle.

   * async with ... as client (Context Manager):
                         This opens a single, unified client session for the duration of the enclosed loop. Instead of wastefully opening and closing a new network connection for every individual website, it reuses underlying network sockets. Once the program exits this block, Python automatically closes the client, cleaning up system memory and freeing up the server's network ports.

    * timeout=MONITOR_TIMEOUT (Global Guardrail): 
                        This applies a predefined time limit to every network request made inside the session. If a target website takes longer than this threshold to establish a connection or transmit data, the client will automatically terminate the request and raise a timeout exception, preventing a slow or frozen external server from stalling our entire monitoring engine.



* **response = await client.get(url)**:
This line commands the HTTP client to send an asynchronous GET request to the target website's web address (url) and wait for the website to send back a reply.

  * client.get(url): This acts like dialing a phone number. It reaches across the internet and asks the server at that specific URL to hand over its webpage data or status. 
  * await (The Pause Button): This is the crucial async keyword. Network requests take time because data has to travel across the physical world. Instead of freezing your entire system while waiting for the website to reply, await tells Python: "Pause this specific task right here, free up the CPU to process other background website checks, and wake me back up the exact millisecond this website responds "
  * Response : Once the target website successfully responds, the stopwatch stops, and all the incoming data (such as the HTML code, JSON data, or the status code like 200 OK) is captured and neatly stored inside a variable named response for your script to analyze. 

                        db.rollback()
  * It is used inside an except block to completely cancel a database transaction if something goes wrong halfway through.                                      


### Important thing to know:
   
* **Uptime** --> Uptime is a metric that measures the total amount of time a computer, server, website, or IT system has been successfully running and available for use. It is the exact opposite of downtime (when a system is crashed, broken, or offline)

                     Uptime Percentage = ((Total Available Time - Downtime)/Total Available Time)*100

* **Latency or  responce time** --> In your uptime monitoring system, Latency (also called Response Time) is the total time it takes for a data packet to travel from your monitoring server to the client's website and back again.
    
    * Excellent (Under 100 ms): Blazing fast. The server is highly optimized, unburdened by traffic, and likely geographically close to your monitor.
    * Good (100 ms – 300 ms): The normal standard for a healthy, well-configured web application.
    * Sluggish (300 ms – 1,000 ms): Noticeable slowdown. The webpage might feel heavy to open. The database might have unoptimized queries, or the server is physically far away (e.g., your monitor is in Europe and the server is in Australia).
    * Poor (1,000 ms – 5,000 ms+): Terrible performance. The application backend is bottlenecked, choking

* **Error Rate**-->In your uptime monitoring system, the Error Rate is the percentage of network requests that fail out of the total requests made during a specific time frame.
While latency tells you how fast the system is responding, and uptime tells you the overall availability, the error rate gives you a precise, statistical look at the reliability and stability of the connection.
                      
                      Error Rate(%)= (number of failed requests/ total request attempted)*100

  What a High Error Rate Usually Means
  * Server Overload (High 5xx Status Errors): The client's server is dropping requests because it's running out of CPU or RAM, or their database connection pool is completely full.
  * Intermittent Network Instability (High Timeouts): There is packet loss or a routing issue between your monitoring server and their web host. The site isn't fully dead, but it's wildly unstable.
  * Bad Deployments (High 4xx Errors): If a developer accidentally pushes a broken update that removes an endpoint, your monitor will start logging a 100% error rate for that specific URL via 404 Not Found status codes.                     

# LAYER:- 3

## Metrics
Metric is simply a standard, quantifiable measurement of a system’s behavior, performance, or health. It is a data point tracked over time that answers the question: "How exactly is my application performing right now compared to yesterday?"

* **The Core Metrics 1 of Your Project**:--
 * Uptime:--Tells you if a service is reliable over time
 * failure rate:--Out of all our attempts, what percentage of the time did the service completely fail to do its job?
 * avg response time 
 * total check

* **The Core Metrics  of Your Project**:-- this usually for the graph of Latency
   * time :--2026-06-24T16:33:10
   * response time
* **The Time Trap** :--We explicitly told the database to save the time using datetime.utcnow(). This is actually a good thing. The database architecture is to always save everything in UTC so that if users from different countries use your app, the database doesn't get confused.

## What the schemma tell or what the schemma,py files do for the project ?
 
 * **Data Validation**:--When a user sends data to your API (like creating a new alert rule), you don't want them sending random text or missing crucial fields. schemas.py checks the data before it ever touches your code or database.
 * **Data Hiding**:--You often don't want to show a user everything stored in your database row.
   * For example, a user database model might store an ID, username, email, and a hashed password.
   * By using a schema like UserResponse, you can tell FastAPI to only return the ID and username, completely shielding the password hash from being sent over the network.





