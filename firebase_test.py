# /home/pi/elderbot/firebase_test.py 

# DEPLOY: Raspberry Pi — run once to verify connection 

# Run: python3 firebase_test.py

from firebase_client import FirebaseClient

import time 

  

print("Connecting to Firebase...") 

fb = FirebaseClient() 

  

print("Writing robot status...") 

fb.update_robot_status(battery=100, health="good") 

  

print("Creating test event...") 

fb.create_event("test", {"message": "Phase 2 connection test", "robot": "elderbot"}) 

  

print("Reading medications...") 

meds = list(fb.get_medications()) 

print("Medications found:", len(meds)) 

  

print("") 

print("SUCCESS: Firebase connection working!") 

print("Check Firebase Console → Firestore → robot_status/main") 

print("Check Firebase Console → Firestore → robot_events") 

print("Open Flutter app → Robot Status screen should show ONLINE") 
