
import os
import re
import sqlite3
import smtplib

from datetime import datetime, timezone
from email.message import EmailMessage
from typing import Dict, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from app.ai_brain import (
    get_ai_response,
    get_quota_type,
    convert_to_tanglish
)

load_dotenv()

app = FastAPI(
    title="VEC VoiceConnect AI",
    description="AI-powered college admission enquiry assistant",
    version="1.6"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE = "data/admission_enquiries.db"

conversations: Dict[str, List[dict]] = {}
management_sessions: Dict[str, dict] = {}


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class CallbackRequest(BaseModel):
    name: str
    phone: str
    course: Optional[str] = None
    quota: Optional[str] = "management"
    message: Optional[str] = None


# =====================================
# DATABASE
# =====================================

def get_db_connection():
    os.makedirs("data", exist_ok=True)
    connection = sqlite3.connect(DATABASE, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS admission_enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT NOT NULL,
            course TEXT,
            quota TEXT,
            message TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT
        )
    """)

    existing_columns = {
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(admission_enquiries)"
        ).fetchall()
    }

    if "cutoff" not in existing_columns:
        connection.execute(
            "ALTER TABLE admission_enquiries ADD COLUMN cutoff TEXT"
        )

    if "school_name" not in existing_columns:
        connection.execute(
            "ALTER TABLE admission_enquiries ADD COLUMN school_name TEXT"
        )

    connection.commit()
    connection.close()


initialize_database()


def save_enquiry(details: dict):
    connection = get_db_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO admission_enquiries
            (
                name, phone, course, quota, message,
                status, created_at, cutoff, school_name
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            details.get("name", "Not provided"),
            details["phone"],
            details.get("course", "Not specified"),
            details.get("quota", "management"),
            details.get(
                "message",
                "Management quota admission enquiry"
            ),
            "Pending",
            datetime.now(timezone.utc).isoformat(),
            details.get("cutoff", "Not provided"),
            details.get("school_name", "Not provided")
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


# =====================================
# EMAIL
# =====================================

def send_management_email(details: dict, enquiry_id: int):

    sender_email = os.getenv("EMAIL_ADDRESS")
    app_password = os.getenv("EMAIL_APP_PASSWORD")
    receiver_email = os.getenv("MANAGEMENT_EMAIL")

    if not all([sender_email, app_password, receiver_email]):
        print("EMAIL ERROR: Email settings missing in .env")
        return False

    email = EmailMessage()
    email["Subject"] = (
        f"New VEC Management Admission Enquiry #{enquiry_id}"
    )
    email["From"] = sender_email
    email["To"] = receiver_email

    email.set_content(f"""
VEC VOICECONNECT AI
NEW MANAGEMENT ADMISSION ENQUIRY

Enquiry Reference: {enquiry_id}

Student Name: {details.get('name', 'Not provided')}
Contact Number: {details.get('phone', 'Not provided')}
12th Cutoff: {details.get('cutoff', 'Not provided')}
School Name: {details.get('school_name', 'Not provided')}
Interested Course: {details.get('course', 'Not specified')}

Quota: Management
Status: Pending

Please verify the details and contact the student
regarding admission and seat availability.
""")

    try:
        with smtplib.SMTP_SSL(
            "smtp.gmail.com", 465, timeout=20
        ) as smtp:
            smtp.login(
                sender_email,
                app_password.replace(" ", "")
            )
            smtp.send_message(email)

        print("Email notification sent successfully.")
        return True

    except Exception as error:
        print("EMAIL SENDING ERROR:", repr(error))
        return False


# =====================================
# MANAGEMENT ENQUIRY
# =====================================

def start_management_enquiry(session_id: str):
    management_sessions[session_id] = {
        "step": "interest",
        "details": {}
    }

    return (
        "Neenga VEC-la Management Quota moolama "
        "admission join panna virumbureengala bro?"
    )


def process_management_reply(session_id: str, message: str):

    session = management_sessions[session_id]
    step = session["step"]
    details = session["details"]

    answer = message.strip()
    lower_answer = answer.lower()

    # 1. INTEREST

    if step == "interest":

        negative_words = [
            "illa", "vendam", "venam", "no",
            "not interested"
        ]

        if any(word in lower_answer for word in negative_words):
            management_sessions.pop(session_id, None)
            return (
                "Seri bro! Parava illa. VEC admission pathi "
                "vera details venumna kelunga."
            ), None

        positive_words = [
            "yes", "aama", "ama", "amam", "venum",
            "virumburen", "interested", "okay", "ok", "seri"
        ]

        if not any(
            re.search(rf"\b{re.escape(word)}\b", lower_answer)
            for word in positive_words
        ):
            return (
                "Management quota-la admission venuma bro? "
                "Aama illa venam nu sollunga."
            ), None

        session["step"] = "name"
        return "Super bro! Student-oda full name enna?", None

    # 2. NAME

    if step == "name":
        if len(answer) < 2:
            return "Student-oda name sollunga bro.", None

        details["name"] = answer
        session["step"] = "cutoff"

        return (
            "Student-oda 12th standard cutoff mark evlo bro?"
        ), None

    # 3. CUTOFF

    if step == "cutoff":
        numbers = re.findall(r"\d+(?:\.\d+)?", answer)

        if not numbers:
            return "12th cutoff mark number-la sollunga bro.", None

        cutoff = float(numbers[0])

        if not 0 <= cutoff <= 200:
            return "Cutoff mark 0 to 200 range-la sollunga bro.", None

        details["cutoff"] = str(cutoff)
        session["step"] = "school"

        return (
            "Neenga endha school-la 12th standard "
            "complete panneenga?"
        ), None

    # 4. SCHOOL

    if step == "school":
        if len(answer) < 2:
            return "School name sollunga bro.", None

        details["school_name"] = answer
        session["step"] = "course"

        return (
            "VEC-la endha course join panna interested-ah "
            "irukkeenga bro?"
        ), None

    # 5. COURSE

    if step == "course":
        if len(answer) < 2:
            return "Interested course name sollunga bro.", None

        details["course"] = answer
        session["step"] = "consent"

        return (
            "Callback arrange panna unga contact number "
            "admissions team-kitta share pannanum. "
            "Unga details share panna consent irukka bro?"
        ), None

    # 6. CONSENT

    if step == "consent":

        if any(word in lower_answer for word in [
            "illa", "vendam", "venam", "no"
        ]):
            management_sessions.pop(session_id, None)
            return (
                "Seri bro. Unga permission illama contact "
                "details share panna maatom."
            ), None

        consent_words = [
            "yes", "aama", "ama", "amam", "okay", "ok", "seri"
        ]

        if not any(
            re.search(rf"\b{re.escape(word)}\b", lower_answer)
            for word in consent_words
        ):
            return (
                "Details admissions team-kitta share panna "
                "okay-va bro?"
            ), None

        session["step"] = "phone"
        return "Ungaloda 10-digit contact number sollunga bro.", None

    # 7. PHONE

    if step == "phone":
        phone = re.sub(r"\D", "", answer)

        if len(phone) == 12 and phone.startswith("91"):
            phone = phone[2:]

        if len(phone) != 10:
            return (
                "Correct-ah 10-digit mobile number sollunga bro."
            ), None

        details["phone"] = phone

        try:
            enquiry_id = save_enquiry(details)
        except Exception as error:
            print("DATABASE SAVE ERROR:", repr(error))
            return (
                "Sorry bro, enquiry save panna technical issue. "
                "Please try again."
            ), None

        email_sent = send_management_email(details, enquiry_id)
        management_sessions.pop(session_id, None)

        if email_sent:
            return (
                "Thank you bro! Unga admission enquiry "
                "successfully save aagiduchu. Demo email "
                "notification send panniyachu. Admissions team "
                "seat availability verify pannitu contact "
                "pannuvanga. Unga enquiry reference number "
                f"{enquiry_id}. Thank you!"
            ), True

        return (
            "Thank you bro! Unga admission enquiry save "
            "aagiduchu. Aana email notification send aagala. "
            "Admin manually check pannuvanga. Unga enquiry "
            f"reference number {enquiry_id}. Thank you!"
        ), False

    management_sessions.pop(session_id, None)
    return "Sorry bro, enquiry process restart pannunga.", None


# =====================================
# HOME
# =====================================

@app.get("/")
async def home():
    return {
        "status": "online",
        "message": "VEC VoiceConnect AI is running!",
        "version": "1.6"
    }


# =====================================
# TANG LISH CONVERSION
# =====================================

@app.post("/tanglish")
async def tanglish_conversion(request: ChatRequest):

    original_text = request.message.strip()

    if not original_text:
        return {
            "original_text": "",
            "converted_text": ""
        }

    try:
        converted_text = await run_in_threadpool(
            convert_to_tanglish,
            original_text
        )

        return {
            "original_text": original_text,
            "converted_text": converted_text
        }

    except Exception as error:
        print("TANGLISH CONVERSION ERROR:", repr(error))

        return {
            "original_text": original_text,
            "converted_text": original_text,
            "error": "Tanglish conversion failed"
        }


# =====================================
# CHAT
# =====================================

@app.post("/chat")
async def chat(request: ChatRequest):

    session_id = request.session_id.strip() or "default"
    message = request.message.strip()

    if not message:
        return {
            "session_id": session_id,
            "user_message": message,
            "ai_response": "Message sollunga bro."
        }

    if session_id not in conversations:
        conversations[session_id] = []

    history = conversations[session_id]

    try:
        # Continue management enquiry
        if session_id in management_sessions:
            answer, email_sent = process_management_reply(
                session_id, message
            )

            history.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": answer}
            ])

            return {
                "session_id": session_id,
                "user_message": message,
                "ai_response": answer,
                "quota_type": "management",
                "route": "management_admissions",
                "enquiry_in_progress": (
                    session_id in management_sessions
                ),
                "email_sent": email_sent
            }

        quota_type = get_quota_type(message)

        # Start management enquiry
        if quota_type == "management":
            answer = start_management_enquiry(session_id)

            history.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": answer}
            ])

            return {
                "session_id": session_id,
                "user_message": message,
                "ai_response": answer,
                "quota_type": "management",
                "route": "management_admissions",
                "enquiry_in_progress": True,
                "email_sent": None
            }

        # Run synchronous AI code safely in a worker thread
        answer = await run_in_threadpool(
            get_ai_response,
            message,
            history
        )

        history.extend([
            {"role": "user", "content": message},
            {"role": "assistant", "content": answer}
        ])

        route = (
            "government_admissions"
            if quota_type == "government"
            else "general_admissions"
        )

        return {
            "session_id": session_id,
            "user_message": message,
            "ai_response": answer,
            "quota_type": quota_type,
            "route": route
        }

    except Exception as error:
        print("CHAT ENDPOINT ERROR:", repr(error))

        return {
            "session_id": session_id,
            "user_message": message,
            "ai_response": (
                "Sorry bro, technical issue. Please try again."
            ),
            "error": str(error)
        }


# =====================================
# CALLBACK
# =====================================

@app.post("/callback")
async def request_callback(request: CallbackRequest):

    details = {
        "name": request.name,
        "phone": request.phone,
        "course": request.course or "Not specified",
        "quota": request.quota or "management",
        "message": request.message or "Callback request",
        "cutoff": "Not provided",
        "school_name": "Not provided"
    }

    try:
        enquiry_id = save_enquiry(details)
        email_sent = send_management_email(details, enquiry_id)

        return {
            "status": "success",
            "message": "Callback request saved!",
            "enquiry_id": enquiry_id,
            "email_sent": email_sent
        }

    except Exception as error:
        print("CALLBACK ERROR:", repr(error))
        return {
            "status": "error",
            "message": "Could not save callback request.",
            "error": str(error)
        }


# =====================================
# VIEW ENQUIRIES
# =====================================

@app.get("/enquiries")
async def get_enquiries():

    connection = get_db_connection()

    try:
        rows = connection.execute("""
            SELECT * FROM admission_enquiries
            ORDER BY id DESC
        """).fetchall()

        return {
            "total": len(rows),
            "enquiries": [dict(row) for row in rows]
        }

    finally:
        connection.close()


# =====================================
# CLEAR CHAT
# =====================================

@app.delete("/chat/{session_id}")
async def clear_chat(session_id: str):

    conversations.pop(session_id, None)
    management_sessions.pop(session_id, None)

    return {
        "message": "Conversation memory cleared!"
    }
