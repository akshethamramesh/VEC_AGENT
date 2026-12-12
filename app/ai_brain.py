
import re
import requests

from app.config import OLLAMA_URL, MODEL_NAME
from app.knowledge import get_relevant_context
from app.prompts import SYSTEM_PROMPT


# =====================================
# LANGUAGE DETECTION
# =====================================

def detect_language(text: str):

    if re.search(r"[\u0B80-\u0BFF]", text):
        return "tamil"

    words = set(re.findall(r"[a-zA-Z]+", text.lower()))

    tanglish_words = {
        "enna", "irukku", "iruka", "venum",
        "pannunga", "pannalama", "sollunga",
        "kekkurenga", "bro", "epdi", "eppadi",
        "evlo", "illa", "aagum", "kidaikkuma",
        "mudichavanga", "padikkanum", "thaguthi",
        "moolama", "pannanum", "irukka",
        "nadakkum", "virumburen", "virumburingala",
        "panneenga", "admission", "join", "kudunga",
        "solunga", "epovum", "iruken", "venam",
        "theriyuma", "mudiyuma", "poga", "padikka"
    }

    if words.intersection(tanglish_words):
        return "tanglish"

    return "english"


# =====================================
# QUOTA DETECTION
# =====================================

def get_quota_type(text: str):

    q = text.lower()

    management_words = [
        "management quota",
        "management seat",
        "management admission",
        "management la",
        "management-ku",
        "management ku"
    ]

    government_words = [
        "government quota",
        "government seat",
        "government admission",
        "govt quota",
        "government la",
        "government-ku",
        "government ku"
    ]

    has_management = any(word in q for word in management_words)
    has_government = any(word in q for word in government_words)

    if has_management and has_government:
        return "both"

    if has_management:
        return "management"

    if has_government:
        return "government"

    return None


# =====================================
# FAST RESPONSES
# =====================================

def get_fast_response(user_message: str):

    q = user_message.lower()
    language = detect_language(user_message)
    quota_type = get_quota_type(user_message)

    # GENERAL ADMISSION

    admission_keywords = [
        "admission process",
        "admission procedure",
        "how to join",
        "join panna",
        "admission sollunga",
        "admission epdi",
        "admission pathi",
        "vec admission",
        "admission details"
    ]

    if any(word in q for word in admission_keywords) and quota_type is None:

        if language == "tanglish":
            return (
                "VEC-la B.E./B.Tech admission-ku 12th std "
                "complete pannirukkanum bro. VEC-la rendu "
                "quota irukku: Government quota and Management "
                "quota. Neenga endha quota-la join panna "
                "virumbureenga?"
            )

        if language == "tamil":
            return (
                "VEC-ல் B.E./B.Tech சேர்க்கைக்கு 12ஆம் வகுப்பு "
                "முடித்திருக்க வேண்டும். VEC-ல் அரசு ஒதுக்கீடு, "
                "மேலாண்மை ஒதுக்கீடு என இரண்டு பிரிவுகள் உள்ளன. "
                "நீங்கள் எந்த ஒதுக்கீட்டில் சேர விரும்புகிறீர்கள்?"
            )

        return (
            "For VEC B.E./B.Tech admission, you must have "
            "completed 12th standard. VEC has two quotas: "
            "Government and Management. Which quota would "
            "you prefer?"
        )

    # DOCUMENT REQUIREMENTS

    document_keywords = [
        "documents",
        "document",
        "what documents",
        "document venum",
        "documents venum",
        "enna documents",
        "enna document",
        "certificate venum",
        "admission documents",
        "xerox copies"
    ]

    if any(word in q for word in document_keywords):

        if language == "tamil":
            return (
                "Government and Management quota admission "
                "rendu perukkum indha documents kondu varanum:\n"
                "1. Passport-size photos - 5\n"
                "2. Community Certificate\n"
                "3. Aadhaar Xerox\n"
                "4. 12th Mark Sheet\n"
                "5. 11th Mark Sheet\n"
                "6. 10th Mark Sheet\n"
                "7. Birth Certificate\n"
                "8. Income Certificate\n"
                "9. TNEA Allotment Order\n"
                "10. Transfer Certificate (TC)\n"
                "11. Conduct Certificate\n"
                "12. First Graduate Certificate (if applicable)\n"
                "Ovvoru document-um 8-10 Xerox copies-um, "
                "original documents-um kondu varunga."
            )

        if language == "tanglish":
            return (
                "Government and Management quota admission "
                "rendu perukkum indha documents kondu vaanga bro:\n"
                "1. Passport-size photos - 5\n"
                "2. Community Certificate\n"
                "3. Aadhaar Xerox\n"
                "4. 12th Mark Sheet\n"
                "5. 11th Mark Sheet\n"
                "6. 10th Mark Sheet\n"
                "7. Birth Certificate\n"
                "8. Income Certificate\n"
                "9. TNEA Allotment Order\n"
                "10. Transfer Certificate (TC)\n"
                "11. Conduct Certificate\n"
                "12. First Graduate Certificate (if applicable)\n"
                "Ovvoru document-um 8-10 Xerox copies eduthuttu "
                "vaanga. Original documents-um kandippa kondu "
                "varanum bro."
            )

        return (
            "For both Government and Management quota admission, "
            "prepare these documents:\n"
            "1. Passport-size photos - 5\n"
            "2. Community Certificate\n"
            "3. Aadhaar photocopy\n"
            "4. 12th Mark Sheet\n"
            "5. 11th Mark Sheet\n"
            "6. 10th Mark Sheet\n"
            "7. Birth Certificate\n"
            "8. Income Certificate\n"
            "9. TNEA Allotment Order\n"
            "10. Transfer Certificate (TC)\n"
            "11. Conduct Certificate\n"
            "12. First Graduate Certificate (if applicable)\n"
            "Keep 8-10 photocopies of each document and bring "
            "the original documents too."
        )

    # COURSES

    course_keywords = [
        "courses", "course", "what courses", "which courses",
        "courses available", "enna courses", "courses irukku",
        "engineering courses", "be courses", "b.e courses",
        "btech courses", "b.tech courses"
    ]

    if any(word in q for word in course_keywords):

        if language == "tanglish":
            return (
                "VEC-la available-a irukkura UG courses:\n"
                "B.E. - Automobile Engineering\n"
                "B.E. - Civil Engineering\n"
                "B.E. - Computer Science and Engineering\n"
                "B.E. - CSE Cyber Security\n"
                "B.E. - Electronics and Communication Engineering\n"
                "B.E. - Electrical and Electronics Engineering\n"
                "B.E. - Electronics and Instrumentation Engineering\n"
                "B.E. - Mechanical Engineering\n"
                "B.Tech - Artificial Intelligence and Data Science\n"
                "B.Tech - Information Technology\n"
                "Endha course pathi details venum bro?"
            )

        if language == "tamil":
            return (
                "VEC-ல் கிடைக்கும் UG படிப்புகள்:\n"
                "B.E. - Automobile Engineering\n"
                "B.E. - Civil Engineering\n"
                "B.E. - Computer Science and Engineering\n"
                "B.E. - CSE Cyber Security\n"
                "B.E. - Electronics and Communication Engineering\n"
                "B.E. - Electrical and Electronics Engineering\n"
                "B.E. - Electronics and Instrumentation Engineering\n"
                "B.E. - Mechanical Engineering\n"
                "B.Tech - Artificial Intelligence and Data Science\n"
                "B.Tech - Information Technology\n"
                "எந்தப் படிப்பு பற்றிய விவரங்கள் வேண்டும்?"
            )

        return (
            "VEC offers the following UG courses:\n"
            "B.E. - Automobile Engineering\n"
            "B.E. - Civil Engineering\n"
            "B.E. - Computer Science and Engineering\n"
            "B.E. - CSE Cyber Security\n"
            "B.E. - Electronics and Communication Engineering\n"
            "B.E. - Electrical and Electronics Engineering\n"
            "B.E. - Electronics and Instrumentation Engineering\n"
            "B.E. - Mechanical Engineering\n"
            "B.Tech - Artificial Intelligence and Data Science\n"
            "B.Tech - Information Technology\n"
            "Which course would you like to know about?"
        )

    # ELIGIBILITY

    eligibility_keywords = [
        "eligibility", "12th qualification",
        "12th eligibility", "12th marks",
        "12th subjects", "thaguthi"
    ]

    if any(word in q for word in eligibility_keywords):

        if language == "tanglish":
            return (
                "VEC B.E./B.Tech admission-ku 12th standard "
                "complete pannirukkanum bro. Subject eligibility "
                "details venuma?"
            )

        if language == "tamil":
            return (
                "VEC B.E./B.Tech சேர்க்கைக்கு 12ஆம் வகுப்பு "
                "முடித்திருக்க வேண்டும். பாடத் தகுதி விவரங்கள் "
                "வேண்டுமா?"
            )

        return (
            "You must complete 12th standard for VEC "
            "B.E./B.Tech admission. Would you like the "
            "subject eligibility details?"
        )

    # GOVERNMENT QUOTA

    if quota_type == "government":

        if language == "tanglish":
            return (
                "VEC-la Government quota admission TNEA "
                "counselling moolama nadakkum bro. "
                "TNEA application details venuma?"
            )

        if language == "tamil":
            return (
                "VEC-ல் அரசு ஒதுக்கீட்டு சேர்க்கை TNEA "
                "கலந்தாய்வு மூலம் நடைபெறும். விண்ணப்ப "
                "விவரங்கள் வேண்டுமா?"
            )

        return (
            "VEC Government quota admissions happen through "
            "TNEA counselling. Would you like application details?"
        )

    # MANAGEMENT QUOTA

    if quota_type == "management":

        if language == "tanglish":
            return (
                "VEC-la Management quota admission Tamil Nadu "
                "Consortium process moolama nadakkum bro. "
                "Enquiry details therinjukkalama?"
            )

        if language == "tamil":
            return (
                "VEC-ல் மேலாண்மை ஒதுக்கீட்டு சேர்க்கை தமிழ்நாடு "
                "கூட்டமைப்பு நடைமுறை மூலம் நடைபெறும். "
                "மேலும் விவரங்கள் வேண்டுமா?"
            )

        return (
            "VEC Management quota admissions follow the Tamil "
            "Nadu Consortium process. Would you like more details?"
        )

    # LATERAL ENTRY

    lateral_keywords = [
        "lateral entry", "diploma",
        "direct second year", "second year admission"
    ]

    if any(word in q for word in lateral_keywords):

        if language == "tanglish":
            return (
                "Diploma mudichavanga VEC-la lateral entry-ku "
                "eligible-ah irukkalam bro. Details venuma?"
            )

        if language == "tamil":
            return (
                "டிப்ளமோ முடித்தவர்கள் lateral entry சேர்க்கைக்கு "
                "தகுதியுடையவர்களாக இருக்கலாம். விவரங்கள் வேண்டுமா?"
            )

        return (
            "Diploma holders may be eligible for lateral entry. "
            "Would you like more details?"
        )

    # ADMISSION CONTACT

    contact_keywords = [
        "contact number", "admission number",
        "phone number", "contact details",
        "number sollunga", "contact pann",
        "call number"
    ]

    if any(word in q for word in contact_keywords):

        if language == "tanglish":
            return (
                "VEC admission enquiry-ku 9123547550 or "
                "8939221120 numbers-la contact pannalam bro."
            )

        if language == "tamil":
            return (
                "VEC சேர்க்கை விசாரணைக்கு 9123547550 அல்லது "
                "8939221120 என்ற எண்களில் தொடர்பு கொள்ளலாம்."
            )

        return (
            "For VEC admission enquiries, contact "
            "9123547550 or 8939221120."
        )

    return None


# =====================================
# MAIN AI RESPONSE
# =====================================

def get_ai_response(user_message: str, history=None):

    language = detect_language(user_message)

    # First check predefined responses
    fast_response = get_fast_response(user_message)

    if fast_response:
        print("FAST RESPONSE USED:", fast_response)
        return fast_response

    # Retrieve VEC knowledge
    try:
        context = get_relevant_context(user_message)

    except Exception as error:
        print("KNOWLEDGE BASE ERROR:", repr(error))
        context = "Official VEC information is temporarily unavailable."

    # Language instruction
    if language == "tanglish":
        language_instruction = (
            "Reply ONLY in natural Tanglish using English letters. "
            "Never use Tamil script."
        )

    elif language == "tamil":
        language_instruction = (
            "Reply ONLY in natural Tamil using Tamil script."
        )

    else:
        language_instruction = (
            "Reply ONLY in clear, simple English."
        )

    complete_system_prompt = f"""
{SYSTEM_PROMPT}

CURRENT MESSAGE LANGUAGE INSTRUCTION:
{language_instruction}

OFFICIAL VEC KNOWLEDGE CONTEXT:
{context}

ADDITIONAL RULES:
- Use official VEC knowledge for factual answers.
- Never invent admission information.
- If information is unavailable, say so.
- Ask only one question at a time.
- Consider previous conversation messages.
- Do not repeat questions already answered.
- Keep responses short and conversational.
"""

    messages = [
        {
            "role": "system",
            "content": complete_system_prompt
        }
    ]

    # Conversation history
    if isinstance(history, list):

        valid_history = []

        for item in history[-8:]:

            if not isinstance(item, dict):
                continue

            role = item.get("role")
            content = item.get("content")

            if role in ["user", "assistant"] and isinstance(content, str):
                valid_history.append({
                    "role": role,
                    "content": content
                })

        messages.extend(valid_history)

    # Current message
    messages.append({
        "role": "user",
        "content": user_message
    })

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "top_p": 0.8,
            "num_predict": 160,
            "num_ctx": 4096
        }
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=90
        )

        response.raise_for_status()

        result = response.json()

        answer = (
            result.get("message", {})
            .get("content", "")
            .strip()
        )

        if answer:
            return answer

        return (
            "Sorry, I couldn't prepare a response. "
            "Please try asking again."
        )

    except requests.exceptions.Timeout:
        print("OLLAMA ERROR: Request timed out.")
        return "Sorry, response konjam late aagudhu. Please try again."

    except requests.exceptions.ConnectionError as error:
        print("OLLAMA CONNECTION ERROR:", repr(error))
        return (
            "AI service connect aagala. "
            "Please check whether Ollama is running."
        )

    except requests.exceptions.HTTPError as error:
        print("OLLAMA HTTP ERROR:", repr(error))
        return "AI service-la temporary issue. Please try again."

    except Exception as error:
        print("AI RESPONSE ERROR:", repr(error))
        return "Sorry, technical issue. Please try again."


# =====================================
# TAMIL SPEECH TO TANGLISH CONVERSION
# =====================================

def convert_to_tanglish(text: str):

    if not text or not text.strip():
        return text

    # Already English/Tanglish: no conversion needed
    if not re.search(r"[\u0B80-\u0BFF]", text):
        return text.strip()

    prompt = f"""
Convert the following Tamil speech recognition text into
natural Tanglish using English letters only.

Rules:
- Write Tamil spoken words using English letters.
- Preserve existing English words, technical terms, names and numbers.
- Do not translate the meaning into English.
- Do not use Tamil script in the output.
- Keep the original meaning.
- Return ONLY the converted sentence.

Examples:
Tamil: வேகத்தில் அட்மிஷன் எப்படி இருக்கு?
Tanglish: VEC la admission epdi irukku?

Tamil: எனக்கு கோர்ஸ் விவரம் வேண்டும்
Tanglish: Enakku course details venum.

Tamil: அரசு ஒதுக்கீட்டில் என்ன டாக்குமெண்ட்ஸ் வேண்டும்?
Tanglish: Government quota la enna documents venum?

Input: {text}

Tanglish:
"""

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": 120
        }
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=45
        )

        response.raise_for_status()

        result = response.json()
        converted = (
            result.get("message", {})
            .get("content", "")
            .strip()
        )

        if converted and not re.search(
            r"[\u0B80-\u0BFF]", converted
        ):
            return converted

        return text.strip()

    except Exception as error:
        print("TANGLISH CONVERSION ERROR:", repr(error))
        return text.strip()
