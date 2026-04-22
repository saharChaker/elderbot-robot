# /home/pi/elderbot/heartbeat.py 

# DEPLOY: Raspberry Pi — runs as systemd service 

  

import time, logging 

from firebase_client import FirebaseClient 

  

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s") 

log = logging.getLogger("heartbeat") 

  

fb = FirebaseClient() 

log.info("Heartbeat service started") 

  

while True: 

    try: 

        fb.update_robot_status(battery=100, health="good") 

        log.info("Status updated") 

    except Exception as e: 

        log.error("Heartbeat error: " + str(e)) 

    time.sleep(30) 
