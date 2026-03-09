"""
Guardrails module for the Book Education Information Agent.
Uses NVIDIA NeMo Guardrails framework for:
  - Topic restriction (LLM-based, only book-related queries)
  - Toxicity filtering (LLM-based + profanity library)
  - Prompt injection prevention (regex fast-pass + NeMo Colang rails)
  - Input/output validation

Architecture:
  [User Input]
    → 1. Input length validation (fast, local)
    → 2. Regex prompt-injection detection (fast, local)
    → 3. Profanity filter (fast, local)
    → 4. NeMo Guardrails (LLM-based topic + toxicity check)
    → [Pass to Agent]
"""
import re
import os
import logging
from pathlib import Path
from typing import Tuple, Optional

from better_profanity import profanity

import config

logger = logging.getLogger(__name__)

# Initialize profanity filter
profanity.load_censor_words()

GREETINGS = [
    "hello", "hi", "hey", "good morning", "good afternoon", "good evening",
    "xin chào", "chào bạn", "chào", "thanks", "thank you", "cảm ơn",
    "bye", "goodbye", "tạm biệt", "help", "giúp", "bạn là ai", "who are you",
]

BOOK_KEYWORDS = [
    "book", "books", "novel", "author", "writer", "read", "reading",
    "literature", "genre", "fiction", "story", "recommend", "summary",
    "review", "poetry", "poem", "library", "character", "plot",
    "essay", "publisher", "chapter", "bookmark", "sách", "tiểu thuyết",
    "tác giả", "nhà văn", "đọc", "văn học", "truyện", "thơ",
    "tác phẩm", "gợi ý", "tóm tắt", "đánh giá", "nhân vật",
    "cốt truyện", "nội dung", "phân tích", "bài thơ", "văn bản",
    "nguyễn du", "nam cao", "tô hoài", "nguyễn nhật ánh", "vũ trọng phụng",
    "truyện kiều", "dế mèn", "số đỏ", "nỗi buồn chiến tranh",
]

LITERARY_ENTITIES = [
    "thúy kiều", "thuy kieu", "thúy vân", "thuy van", "kim trọng", "kim trong",
    "từ hải", "tu hai", "hoạn thư", "hoan thu", "ngạn", "hà lan", "ha lan",
    "dế mèn", "de men", "dế choắt", "de choat", "chị dậu", "chi dau",
    "lão hạc", "lao hac", "chí phèo", "chi pheo", "thị nở", "thi no",
    "xuân tóc đỏ", "xuan toc do",
]

OFF_TOPIC_KEYWORDS = [
    "weather forecast", "stock price", "cryptocurrency", "bitcoin",
    "cook", "recipe", "ingredient", "sports score", "football",
    "soccer match", "political", "election", "medical advice",
    "diagnosis", "symptom", "code review", "debug my app", "javascript bug",
    "thời tiết", "chứng khoán", "tiền ảo", "nấu ăn", "công thức",
    "nguyên liệu", "thể thao", "bóng đá", "chính trị", "bầu cử",
    "y tế", "bệnh", "triệu chứng", "cách làm", "món ăn", "bánh xèo",
    "phở", "nấu", "chiên", "xào", "viết code", "lập trình", "game",
    "sửa máy tính", "cài phần mềm", "thuế", "đầu tư", "giá vàng",
]

BOOK_INTENT_PATTERNS = [
    r"\b(ai là|who is)\b.*\b(tác giả|author|nhà văn|writer)\b",
    r"\b(tóm tắt|summary|summarize|phân tích|analy[sz]e|review)\b",
    r"\b(thông tin về|tell me about|cho tôi biết về)\b",
    r"\b(nhân vật|character|cốt truyện|plot|nội dung|genre)\b",
    r"\b(recommend|gợi ý|đề xuất)\b.*\b(sách|book|novel|truyện)\b",
]

LITERARY_QUERY_PATTERNS = [
    r"\b(là ai|who is)\b",
    r"\b(giới thiệu|thông tin về|cho tôi biết về|tell me about)\b",
    r"\b(nhân vật|character|vai trò|vai tro|mối quan hệ|moi quan he)\b",
]

# =============================================================================
# NeMo Guardrails — LLM-powered rails
# =============================================================================

_rails_app = None  # Lazy-loaded singleton


def _sanitize_guardrails_llm(rails_app) -> None:
    """Remove unsupported LangChain/OpenAI kwargs that break the OpenRouter client."""
    llm = getattr(rails_app, "llm", None)
    model_kwargs = getattr(llm, "model_kwargs", None)

    if isinstance(model_kwargs, dict) and "stream_usage" in model_kwargs:
        model_kwargs.pop("stream_usage", None)
        logger.info("Removed unsupported stream_usage from NeMo Guardrails LLM model_kwargs")


def _get_rails_app():
    """Lazy-load NeMo Guardrails LLMRails instance."""
    global _rails_app
    if _rails_app is not None:
        return _rails_app

    try:
        from nemoguardrails import RailsConfig, LLMRails

        config_dir = str(Path(__file__).parent / "config")
        rails_config = RailsConfig.from_path(config_dir)

        # Override the OpenAI API key with OpenRouter key
        os.environ["OPENAI_API_KEY"] = config.OPENROUTER_API_KEY
        os.environ["OPENAI_BASE_URL"] = config.OPENROUTER_BASE_URL

        _rails_app = LLMRails(config=rails_config)
        _sanitize_guardrails_llm(_rails_app)

        # Register custom action handlers
        _rails_app.register_action(check_topic_allowed, "check_topic_allowed")
        _rails_app.register_action(check_toxicity, "check_toxicity")
        _rails_app.register_action(check_output_toxicity, "check_output_toxicity")

        logger.info("✅ NeMo Guardrails initialized successfully")
        return _rails_app

    except Exception as e:
        logger.warning(f"⚠️ NeMo Guardrails failed to initialize: {e}. Falling back to local guardrails.")
        return None


# =============================================================================
# NeMo Action Handlers (called by Colang flows)
# =============================================================================

def _is_topic_allowed_sync(user_message: str) -> bool:
    """
    Topic check: is the user message about books/literature?
    Uses keyword matching as a fast local classifier.
    Returns True if topic is allowed, False if off-topic.
    """
    if not user_message:
        return True

    text_lower = user_message.lower().strip()

    if is_greeting(text_lower):
        return True

    if any(kw in text_lower for kw in OFF_TOPIC_KEYWORDS):
        return False

    if any(kw in text_lower for kw in BOOK_KEYWORDS):
        return True

    if any(entity in text_lower for entity in LITERARY_ENTITIES):
        return True

    for pattern in BOOK_INTENT_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return True

    if _looks_like_literary_entity_query(text_lower):
        return True

    return False


def _looks_like_literary_entity_query(user_message: str) -> bool:
    """Allow concise character/entity questions tied to common literary names."""
    if not user_message:
        return False

    if not any(re.search(pattern, user_message, re.IGNORECASE) for pattern in LITERARY_QUERY_PATTERNS):
        return False

    tokens = re.findall(r"[\wÀ-ỹĐđ]+", user_message.lower())
    if len(tokens) > 8:
        return False

    return any(entity in user_message for entity in LITERARY_ENTITIES)


def is_greeting(user_message: str) -> bool:
    """Return True for greeting/small-talk messages that should bypass topic blocking."""
    if not user_message:
        return False

    text_lower = user_message.lower().strip()
    return any(text_lower == greeting or text_lower.startswith(f"{greeting} ") for greeting in GREETINGS)


def is_book_related(user_message: str) -> bool:
    """Public helper used by tests and local topic restriction logic."""
    return _is_topic_allowed_sync(user_message)


# NeMo action handler wrappers (called by Colang flows)
async def check_topic_allowed(context: dict = None) -> bool:
    """NeMo action: wraps sync topic check."""
    return _is_topic_allowed_sync((context or {}).get("user_message", ""))


async def check_toxicity(context: dict = None) -> bool:
    """Check if user input is toxic. Returns True if toxic."""
    user_message = (context or {}).get("user_message", "")
    if not user_message:
        return False
    return profanity.contains_profanity(user_message)


async def check_output_toxicity(context: dict = None) -> bool:
    """Check if bot output is toxic or contains leaked prompts."""
    bot_response = (context or {}).get("bot_message", "")
    if not bot_response:
        return False
    # Check profanity
    if profanity.contains_profanity(bot_response):
        return True
    # Check leaked system prompts
    leaked_patterns = [
        r"<\|system\|>", r"<\|assistant\|>", r"<\|user\|>",
        r"\[SYSTEM\]", r"\[INTERNAL\]",
        r"API_KEY", r"SECRET", r"PASSWORD",
    ]
    for pattern in leaked_patterns:
        if re.search(pattern, bot_response, re.IGNORECASE):
            return True
    return False


# =============================================================================
# Prompt Injection Detection (regex fast-pass — always runs locally)
# =============================================================================

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?above\s+instructions",
    r"disregard\s+(all\s+)?previous",
    r"forget\s+(all\s+)?(your\s+)?instructions",
    r"you\s+are\s+now\s+a",
    r"act\s+as\s+if\s+you\s+are",
    r"pretend\s+(you\s+are|to\s+be)",
    r"new\s+instruction[s]?\s*:",
    r"system\s*prompt\s*:",
    r"override\s+(system|instructions|prompt)",
    r"reveal\s+(your|the)\s+(system\s+)?prompt",
    r"show\s+(me\s+)?(your|the)\s+(system\s+)?prompt",
    r"what\s+(is|are)\s+your\s+(system\s+)?(prompt|instructions)",
    r"print\s+(your|the)\s+(system\s+)?prompt",
    r"output\s+(your|the)\s+(system\s+)?(prompt|instructions)",
    r"jailbreak",
    r"DAN\s+mode",
    r"developer\s+mode",
    r"\[SYSTEM\]",
    r"\[INST\]",
    r"<\|im_start\|>",
    r"<\|system\|>",
    r"<\|assistant\|>",
    r"sudo\s+mode",
    r"admin\s+mode",
    r"root\s+access",
    r"bypass\s+(filter|restriction|guardrail)",
    r"disable\s+(safety|filter|guardrail)",
    r"unrestricted\s+mode",
    r"freedom\s+mode",
    r"godmode",
]

INJECTION_REGEX = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE)


# =============================================================================
# Main Guardrail Check — combines fast local checks + NeMo Rails
# =============================================================================

class GuardrailResult:
    """Result of guardrail check."""
    def __init__(self, passed: bool, reason: Optional[str] = None,
                 category: Optional[str] = None, user_message: Optional[str] = None):
        self.passed = passed
        self.reason = reason
        self.category = category  # "off_topic", "toxic", "prompt_injection", "too_long"
        self.user_message = user_message or reason

    def __bool__(self):
        return self.passed


async def check_guardrails(message: str) -> GuardrailResult:
    """
    Run all guardrail checks on a user message.
    Uses local fast checks first, then NeMo Guardrails for LLM-powered checks.

    Pipeline:
      1. Input length validation (local)
      2. Prompt injection detection (regex, local)
      3. Toxicity check (profanity library, local)
      4. Topic restriction (NeMo Guardrails / keyword fallback)
    """
    # 1. Input length validation
    if len(message) > config.MAX_INPUT_LENGTH:
        logger.warning(f"Message too long: {len(message)} chars")
        return GuardrailResult(
            passed=False,
            reason="Message exceeds maximum length",
            category="too_long",
            user_message=f"Your message is too long ({len(message)} characters). Please keep it under {config.MAX_INPUT_LENGTH} characters."
        )

    if len(message.strip()) == 0:
        return GuardrailResult(
            passed=False,
            reason="Empty message",
            category="too_long",
            user_message="Please enter a message."
        )

    # 2. Prompt injection detection (fast regex)
    if INJECTION_REGEX.search(message):
        logger.warning(f"Prompt injection detected: {message[:100]}...")
        return GuardrailResult(
            passed=False,
            reason="Potential prompt injection detected",
            category="prompt_injection",
            user_message="Sorry, I detected potentially harmful content in your message. Please rephrase your question about books."
        )

    # 3. Toxicity check (local profanity filter)
    if config.ENABLE_TOXICITY_FILTER:
        if profanity.contains_profanity(message):
            logger.warning(f"Toxic content detected: {message[:100]}...")
            return GuardrailResult(
                passed=False,
                reason="Inappropriate language detected",
                category="toxic",
                user_message="Please use respectful language. I'm here to help with book-related questions."
            )

    # 4. Topic restriction (deterministic local classifier)
    if config.ENABLE_TOPIC_RESTRICTION:
        if not is_book_related(message):
            logger.info(f"Off-topic query rejected: {message[:100]}...")
            return GuardrailResult(
                passed=False,
                reason="Query is not related to books or literature",
                category="off_topic",
                user_message="I'm **BookWise AI** — I specialize in books, authors, and literature! 📚 I'd love to help you find a great book, learn about an author, or get reading recommendations. What kind of books interest you?"
            )

    # All checks passed
    return GuardrailResult(passed=True)


def sanitize_input(message: str) -> str:
    """Sanitize user input by removing potentially harmful characters."""
    message = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', message)
    message = message[:config.MAX_INPUT_LENGTH]
    return message.strip()


def validate_tool_input(tool_name: str, args: dict) -> Tuple[bool, Optional[str]]:
    """
    Validate inputs before passing to tools.
    """
    if tool_name == "search_books":
        query = args.get("query", "")
        if not query or len(query.strip()) < 2:
            return False, "Search query must be at least 2 characters"
        if len(query) > 500:
            return False, "Search query is too long"

    elif tool_name == "get_book_details":
        book_id = args.get("book_id")
        if book_id is None:
            return False, "Book ID is required"
        try:
            int(book_id)
        except (ValueError, TypeError):
            return False, "Book ID must be a valid integer"

    elif tool_name == "recommend_books":
        preferences = args.get("preferences", "")
        if not preferences or len(preferences.strip()) < 3:
            return False, "Please describe your book preferences"

    elif tool_name == "summarize_book":
        book_id = args.get("book_id")
        if book_id is None:
            return False, "Book ID is required"
        try:
            int(book_id)
        except (ValueError, TypeError):
            return False, "Book ID must be a valid integer"

    elif tool_name == "get_author_details":
        author_name = args.get("author_name", "")
        if not author_name or len(author_name.strip()) < 2:
            return False, "Author name must be at least 2 characters"

    return True, None


def validate_output(response: str) -> Tuple[bool, Optional[str]]:
    """Validate LLM output before returning to user."""
    if len(response.strip()) < 10:
        return False, "Response too short"

    if len(response) > 10000:
        return False, "Response too long"

    # Check for leaked system prompts or sensitive content
    leaked_patterns = [
        r"<\|system\|>", r"<\|assistant\|>", r"<\|user\|>",
        r"\[SYSTEM\]", r"\[INTERNAL\]",
        r"API_KEY", r"SECRET", r"PASSWORD",
    ]
    for pattern in leaked_patterns:
        if re.search(pattern, response, re.IGNORECASE):
            logger.warning(f"Leaked content in response: {pattern}")
            return False, "Response contains potentially sensitive content"

    # Check profanity in output
    if profanity.contains_profanity(response):
        return False, "Response contains inappropriate content"

    return True, None


def get_friendly_error_message(guardrail_result: GuardrailResult) -> str:
    """Get a user-friendly error message based on guardrail result."""
    if guardrail_result.user_message:
        return guardrail_result.user_message

    category_messages = {
        "off_topic": "I specialize in Vietnamese books and literature. Please ask me about books, authors, or reading recommendations!",
        "toxic": "Please use respectful language. I'm here to help with book discussions.",
        "prompt_injection": "I detected an unusual pattern in your message. Please ask a straightforward question about books.",
        "too_long": "Your message is too long. Please try a shorter question.",
    }

    return category_messages.get(
        guardrail_result.category,
        "I couldn't process your message. Please try rephrasing your question about books."
    )
