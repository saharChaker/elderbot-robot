# /home/pi/elderbot/firebase_client.py
# Central Firebase connection module

import firebase_admin
from firebase_admin import credentials, firestore, storage
from datetime import datetime, date
import logging, json, os

log = logging.getLogger("firebase")

CREDS = "/home/pi/elderbot/firebase_credentials.json"
CONFIG = "/home/pi/elderbot/config.json"


class FirebaseClient:
    def __init__(self):
        # Initialize Firebase only once
        if not firebase_admin._apps:
            cred = credentials.Certificate(CREDS)
            firebase_admin.initialize_app(cred, {
                "storageBucket": "elderbot-caregiver.firebasestorage.app"
            })

        self.db = firestore.client()
        self.bucket = storage.bucket()

        with open(CONFIG) as f:
            cfg = json.load(f)

        self.user_id = cfg["userId"]
        self.elder_name = cfg.get("elderName", "Elder")

        log.info("Firebase connected. User: " + self.user_id)

    # ── Robot Status (heartbeat — called every 30s) ──────────────────
    def update_robot_status(self, battery=100, health="good"):
        self.db.collection("robot_status").document("main").set({
            "last_seen": firestore.SERVER_TIMESTAMP,
            "elder_name": self.elder_name,
            "battery_level": battery,
            "system_health": health,
            "status": "online",
            "uptime": int(datetime.now().timestamp()),
        }, merge=True)

    # ── Robot Events → Flutter RobotEventListener ───────────────────
    def create_event(self, event_type, data):
        self.db.collection("robot_events").add({
            "userId": self.user_id,
            "type": event_type,
            "data": data,
            "processed": False,
            "timestamp": firestore.SERVER_TIMESTAMP,
        })
        log.info("Event: " + event_type)

    # ── Direct Alerts → Flutter AlertService ────────────────────────
    def create_alert(self, alert_type, message, severity="medium", metadata=None):
        (self.db.collection("users").document(self.user_id)
            .collection("data").document("alerts")
            .collection("items").add({
                "userId": self.user_id,
                "type": alert_type,
                "message": message,
                "severity": severity,
                "timestamp": firestore.SERVER_TIMESTAMP,
                "acknowledged": False,
                "read": False,
                "resolved": False,
                "metadata": metadata or {},
            }))
        log.warning("Alert created: " + alert_type)

    # ── Save conversation → Flutter ActivityLogScreen ───────────────
    def save_conversation(self, text, sentiment, topic, duration_secs):
        (self.db.collection("users").document(self.user_id)
            .collection("data").document("conversations")
            .collection("items").add({
                "userId": self.user_id,
                "text": text,
                "sentiment": sentiment,
                "topic": topic,
                "duration": duration_secs,
                "timestamp": firestore.SERVER_TIMESTAMP,
            }))

    # ── Read Medications → ReminderScheduler ────────────────────────
    def get_medications(self):
        return (self.db.collection("users").document(self.user_id)
            .collection("data").document("medications")
            .collection("items").where("active", "==", True).stream())

    def get_water_reminders(self):
        return (self.db.collection("users").document(self.user_id)
            .collection("data").document("water_reminders")
            .collection("items").where("active", "==", True).stream())

    def get_exercises(self):
        return (self.db.collection("users").document(self.user_id)
            .collection("data").document("exercise_reminders")
            .collection("items").stream())

    def get_appointments(self):
        return (self.db.collection("users").document(self.user_id)
            .collection("data").document("appointments")
            .collection("items").where("status", "==", "scheduled").stream())

    # ── Read Jokes (Firestore, not Storage) ─────────────────────────
    def get_jokes(self):
        return list(
            self.db.collection("users").document(self.user_id)
            .collection("uploads").document("jokes")
            .collection("items").stream()
        )

    # ── Command Listener → CommandListener module ───────────────────
    def listen_commands(self, callback):
        return (self.db.collection("robot_status").document("main")
            .collection("commands")
            .where("status", "==", "pending")
            .on_snapshot(callback))

    # ── Medication History ──────────────────────────────────────────
    def is_medication_taken_today(self, med_id, scheduled_time):
        today = date.today().isoformat()  # "yyyy-MM-dd"
        docs = (self.db.collection("users").document(self.user_id)
            .collection("data").document("medication_history")
            .collection("items")
            .where("medication_id", "==", med_id)
            .where("date", "==", today)
            .where("scheduled_time", "==", scheduled_time)
            .limit(1).get())
        return len(docs) > 0
