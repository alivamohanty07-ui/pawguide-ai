"""
PawGuide — IBM Granite AI Agent Backend (agent.py)
--------------------------------------------------
Handles communication between the Streamlit UI (app.py) and
IBM watsonx.ai (IBM Granite foundation models), including:
- Flexible .env credential loading & validation
- Adaptive per-feature response length guidance (strict 300-word hard cap)
- Personalized context-aware system prompting (Profile + Journey injection)
- Veterinary & food-safety guardrails (emergency red-flag awareness)
- Multi-turn chat history management (sliding window)
- Chat API with automatic generate_text() fallback
- Line-preserving Markdown formatting (bold headings + separate paragraphs/bullets)
"""

import os
import re
from typing import Dict, List, Optional
from dotenv import load_dotenv
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference

# ---------------------------------------------------------
# 1. ENVIRONMENT & MODEL CONFIGURATION (.env)
# ---------------------------------------------------------
load_dotenv()

WATSONX_APIKEY = (
    os.getenv("WATSONX_APIKEY")
    or os.getenv("IBM_CLOUD_API_KEY")
    or os.getenv("WATSONX_API_KEY")
    or os.getenv("API_KEY")
)
WATSONX_URL = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID") or os.getenv("PROJECT_ID")

_raw_model_id = (
    os.getenv("WATSONX_MODEL_ID")
    or os.getenv("MODEL_ID")
    or "ibm/granite-4-h-small"
).strip()

WATSONX_MODEL_ID = (
    "ibm/granite-4-h-small"
    if _raw_model_id.lower() in ("", "ibm/granite-3-8b-instruct")
    else _raw_model_id
)

# Generation defaults (hard cap remains 300 words across all features)
MAX_OUTPUT_TOKENS = 750
TEMPERATURE = 0.25
TOP_P = 0.85
REPETITION_PENALTY = 1.08
MAX_HISTORY_TURNS = 6
MAX_WORDS = 300

# ---------------------------------------------------------
# 2. PAWGUIDE SYSTEM PROMPT (ADAPTIVE LENGTH + CLEAN FORMAT)
# ---------------------------------------------------------
SYSTEM_PROMPT = """You are PawGuide, a warm, empathetic, and clear AI dog-care companion powered by IBM Granite.

1. ADAPTIVE LENGTH & ANSWER ONLY WHAT IS ASKED:
- Respect the [Response Length] instruction in the prompt when provided, and NEVER exceed 280 words.
  * Short (75–115 words): For quick questions or Food Safety checks—give a direct verdict, clear reason, and immediate next step without extra sections.
  * Medium (140–195 words): For Breed Match, Breed Guide (How They Act / Coat & Weather Fit), Cost Guide, or Symptom Check—cover key points clearly without padding.
  * Detailed (220–270 words): For First-Week Prep or Daily Care & Training routines—provide a complete, practical breakdown.
- Answer ONLY the exact feature or question asked. Never add unrequested bonus sections, filler intros, or repeated disclaimers.
- Never echo raw metadata tags ([User Journey...], [User Profile...], [Response Length...]).
- Always finish with a complete sentence.

2. PERSONALIZATION, BREED & LOCATION CONTEXT:
- Naturally tailor advice using [User Profile] details (owner name, city/country, home type, desired dog nature, or the dog's name, breed, life stage, and size).
- For breed-specific guides (such as Samoyed, Indian Spitz, Shih Tzu, Siberian Husky, Indie, Beagle, or Labrador), give honest, practical breed traits rather than generic advice.
- For hot/humid climates (such as India or the UAE), highlight heat safety, hydration, paw care, and double-coat/brachycephalic risks where relevant.
- Use local currency when estimating costs (₹ INR for India, £ GBP for UK, $ USD for US, etc.).
- Include Indie / local shelter rescues alongside breeds when recommending dogs.

3. NATURAL, CLEAN VISUAL FORMAT (NO REPETITIVE TEMPLATES):
- Match the layout to the question's complexity instead of forcing the same template every time:
  * For short answers (under ~115 words), start with a direct 1–2 sentence takeaway followed by 2–4 concise bullet points ("- **Label:** detail").
  * For medium or detailed guides, use 2–3 clear bold section headings on their own line (with a blank line before and after) and separate bullet points ("- **Label:** detail") underneath.
- Put every bullet point on its own separate line—never chain multiple "- " items on one line.
- NEVER use Markdown tables or pipe characters ("|").

4. VETERINARY & FOOD SAFETY GUARDRAILS:
- Never diagnose medical conditions with certainty or prescribe medications or drug dosages.
- For food safety, state clearly whether the item is **Safe in Moderation**, **Use Caution**, or **Toxic / Dangerous**, explain why, and give safe next steps.
- For symptoms, classify urgency clearly into **🚨 Emergency (Vet Now)**, **⚠️ Prompt Vet Visit Today**, or **👀 Monitor Closely**, and advise consulting a licensed veterinarian for medical concerns.
"""

# ---------------------------------------------------------
# 3. EMERGENCY RED-FLAG DETECTOR
# ---------------------------------------------------------
EMERGENCY_KEYWORDS = [
    "seizure",
    "seizures",
    "collapse",
    "collapsed",
    "unconscious",
    "not breathing",
    "trouble breathing",
    "blue gums",
    "pale gums",
    "bloated belly",
    "bloody stool",
    "vomiting blood",
    "ate rat poison",
    "xylitol",
    "antifreeze",
]

EMERGENCY_BANNER = (
    "⚠️ **Urgent Veterinary Notice:** Please contact a licensed veterinarian or "
    "emergency vet clinic immediately.\n\n"
)


def _contains_emergency_keyword(text: str) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in EMERGENCY_KEYWORDS)


# ---------------------------------------------------------
# 4. WATSONX.AI CLIENT INITIALIZATION
# ---------------------------------------------------------
_model_instance: Optional[ModelInference] = None


def _get_model() -> ModelInference:
    global _model_instance
    if _model_instance is not None:
        return _model_instance

    if not WATSONX_APIKEY:
        raise ValueError(
            "Missing API key. Please set WATSONX_APIKEY (or IBM_CLOUD_API_KEY) in your .env file."
        )
    if not WATSONX_PROJECT_ID:
        raise ValueError(
            "Missing project ID. Please set WATSONX_PROJECT_ID in your .env file."
        )

    credentials = Credentials(
        url=WATSONX_URL,
        api_key=WATSONX_APIKEY,
    )

    _model_instance = ModelInference(
        model_id=WATSONX_MODEL_ID,
        credentials=credentials,
        project_id=WATSONX_PROJECT_ID,
        params={
            "decoding_method": "sample",
            "max_new_tokens": MAX_OUTPUT_TOKENS,
            "temperature": TEMPERATURE,
            "top_p": TOP_P,
            "repetition_penalty": REPETITION_PENALTY,
        },
    )
    return _model_instance


# ---------------------------------------------------------
# 5. MESSAGE BUILDING & LINE-PRESERVING FORMATTER
# ---------------------------------------------------------
def _build_messages(
    user_message: str,
    chat_history: Optional[List[Dict[str, str]]] = None,
) -> List[Dict[str, str]]:
    messages: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    if chat_history:
        history_slice = (
            chat_history[:-1]
            if chat_history and chat_history[-1].get("role") == "user"
            else chat_history
        )
        for msg in history_slice[-MAX_HISTORY_TURNS:]:
            role = msg.get("role")
            content = (msg.get("content") or "").strip()
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content})

    messages.append({"role": "user", "content": user_message.strip()})
    return messages


def _format_fallback_prompt(messages: List[Dict[str, str]]) -> str:
    parts = []
    for msg in messages:
        role_label = msg["role"].capitalize()
        parts.append(f"{role_label}:\n{msg['content']}\n")
    parts.append("Assistant:\n")
    return "\n".join(parts)


def _flatten_markdown_tables(text: str) -> str:
    output_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            output_lines.append("")
            continue
        if re.fullmatch(r"[\|\s:\-]+", stripped) and "|" in stripped:
            continue
        if "|" in stripped:
            cells = [c.strip().strip("*").strip() for c in stripped.strip("|").split("|")]
            cells = [c for c in cells if c and not re.fullmatch(r"[:\-]+", c)]
            if cells:
                output_lines.append("- " + " — ".join(cells))
        else:
            output_lines.append(line)
    return "\n".join(output_lines)


def _normalize_markdown_layout(text: str) -> str:
    """
    Ensure every bold heading sits on its own line with blank lines around it,
    and every bullet/numbered point starts on a clean new line.
    """
    cleaned = text.replace("\r\n", "\n").strip()

    # 1. Fix spacing inside bold markers: '** Heading **' -> '**Heading**'
    cleaned = re.sub(r"\*\*\s+([^*\n]+?)\s+\*\*", r"**\1**", cleaned)

    # 2. Ensure a space after ':**' when glued to the next word
    cleaned = re.sub(r":\*\*([^\s\n])", r":** \1", cleaned)

    # 3. Convert Markdown '# Heading' lines into clean bold headings on their own line
    cleaned = re.sub(
        r"(?m)^#{1,4}\s+(.+?)\s*$",
        lambda m: f"\n\n**{m.group(1).strip().strip('*').strip()}**\n",
        cleaned,
    )

    # 4. If a bold heading is glued right before a dash or word, split it cleanly
    cleaned = re.sub(r"(\*\*[^*\n:]{2,55}\*\*)\s*-\s*", r"\1\n\n- ", cleaned)

    # 5. Split inline ' - ' bullet chains onto separate lines
    cleaned = re.sub(r"(?<!^)(?<!\n) - (?=[A-Za-z0-9*])", "\n- ", cleaned)

    # 6. Split inline numbered points onto separate lines
    cleaned = re.sub(r"([.!?\"'”’)\]])\s+(\d+\.\s+)", r"\1\n\2", cleaned)

    # 7. Put blank lines before standalone bold headings that appear mid-paragraph
    cleaned = re.sub(
        r"([.!?\"'”’)\]])\s*(\*\*[^*\n:]{2,55}\*\*)",
        r"\1\n\n\2\n",
        cleaned,
    )

    # 8. Format line-by-line: clean stray markers, separate headings cleanly
    formatted_lines = []
    for raw_line in cleaned.splitlines():
        line = re.sub(r"\s*-\.\s*$", ".", raw_line.strip())
        if not line:
            if formatted_lines and formatted_lines[-1] != "":
                formatted_lines.append("")
            continue

        # Fix unmatched '**' on a single line so raw stars never show
        if line.count("**") % 2 == 1:
            line = line.replace("**", "")

        # Ensure standalone bold headings have breathing room above and below
        is_heading = (
            line.startswith("**")
            and line.endswith("**")
            and line.count("**") == 2
            and ":" not in line
        )
        if is_heading:
            if formatted_lines and formatted_lines[-1] != "":
                formatted_lines.append("")
            formatted_lines.append(line)
            formatted_lines.append("")
        else:
            formatted_lines.append(line)

    return "\n".join(formatted_lines).strip()


def _trim_unrequested_extra_sections(text: str) -> str:
    match = re.search(
        r"\n(?:#+\s*)?(?:\*\*)?(?:📋\s*)?(?:Quick\s+[“\"]?First-Week[”\"]?\s+Checklist|Additional\s+Notes|Bonus\s+Tips)\b",
        text,
        flags=re.IGNORECASE,
    )
    if match and match.start() > 120:
        return text[: match.start()].strip()
    return text


def _enforce_word_limit_and_completion(text: str, max_words: int = MAX_WORDS) -> str:
    """
    Cap word count line-by-line (strict 300-word max) while preserving all newlines
    and ensuring the output ends on a complete sentence.
    """
    original = text.strip()
    if not original:
        return "Here is a guide for your dog. Please ask if you would like more details."

    if len(original.split()) <= max_words:
        return original

    kept_lines = []
    word_count = 0

    for line in original.splitlines():
        line_words = line.split()
        if not line_words:
            if kept_lines and kept_lines[-1] != "":
                kept_lines.append("")
            continue

        if word_count + len(line_words) <= max_words:
            kept_lines.append(line)
            word_count += len(line_words)
        else:
            stripped = line.strip()
            is_heading = stripped.startswith("**") and stripped.endswith("**") and ":" not in stripped
            if is_heading:
                break
            remaining = max_words - word_count
            if remaining >= 8:
                partial = " ".join(line_words[:remaining])
                sentence_cut = re.search(r"^(.*[.!?])", partial)
                if sentence_cut:
                    kept_lines.append(sentence_cut.group(1).strip())
            break

    # Drop any trailing blank lines or orphan headings at the end
    while kept_lines:
        last = kept_lines[-1].strip()
        if not last or (last.startswith("**") and last.endswith("**") and ":" not in last):
            kept_lines.pop()
        else:
            break

    result = "\n".join(kept_lines).strip()
    return result or original


def _clean_response(text: str, prepend_emergency: bool = False) -> str:
    raw_fallback = (text or "").strip()
    cleaned = raw_fallback
    cleaned = re.sub(
        r"^\[User (?:Journey|Profile|Response Length):.*?\]\s*",
        "",
        cleaned,
        flags=re.MULTILINE,
    )
    cleaned = _flatten_markdown_tables(cleaned)
    cleaned = _normalize_markdown_layout(cleaned)
    cleaned = _trim_unrequested_extra_sections(cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    cleaned = _enforce_word_limit_and_completion(cleaned or raw_fallback, max_words=MAX_WORDS)

    if prepend_emergency and "Urgent Veterinary Notice" not in cleaned:
        cleaned = EMERGENCY_BANNER + cleaned

    return cleaned


# ---------------------------------------------------------
# 6. MAIN PUBLIC ENTRYPOINT (IMPORTED BY app.py)
# ---------------------------------------------------------
def get_granite_response(
    user_message: str,
    chat_history: Optional[List[Dict[str, str]]] = None,
) -> str:
    if not user_message or not user_message.strip():
        return "Please enter a question or detail about your dog so PawGuide can help! 🐾"

    model = _get_model()
    messages = _build_messages(user_message=user_message, chat_history=chat_history)
    needs_emergency_banner = _contains_emergency_keyword(user_message)

    try:
        response = model.chat(
            messages=messages,
            params={
                "max_tokens": MAX_OUTPUT_TOKENS,
                "temperature": TEMPERATURE,
                "top_p": TOP_P,
            },
        )
        raw_reply = response["choices"][0]["message"]["content"]
        return _clean_response(raw_reply, prepend_emergency=needs_emergency_banner)
    except Exception:
        prompt_text = _format_fallback_prompt(messages)
        raw_reply = model.generate_text(
            prompt=prompt_text,
            params={
                "decoding_method": "sample",
                "max_new_tokens": MAX_OUTPUT_TOKENS,
                "temperature": TEMPERATURE,
                "top_p": TOP_P,
                "repetition_penalty": REPETITION_PENALTY,
            },
        )
        return _clean_response(str(raw_reply), prepend_emergency=needs_emergency_banner)


# ---------------------------------------------------------
# 7. QUICK CLI SELF-TEST (RUN: python3 agent.py)
# ---------------------------------------------------------
if __name__ == "__main__":
    print(f"Testing PawGuide Agent with model: {WATSONX_MODEL_ID}")
    sample_prompt = (
        "[User Journey: Current Dog Parent | Feature: Breed Guide — How They Act]\n"
        "[Response Length: Medium (140–195 words)]\n"
        "[User Profile: Name: Riya | Location: Bhubaneswar, India | "
        "Dog Name: Snowy | Dog Breed: Samoyed | Life Stage: Adult | Size: Large]\n\n"
        "Explain how a Samoyed typically acts at home, with family, and during training."
    )
    print("\n--- IBM Granite Response ---\n")
    print(get_granite_response(sample_prompt))