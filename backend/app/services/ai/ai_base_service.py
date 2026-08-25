import json
import logging
import re
from typing import Any, Dict, Optional

from app.core.config import settings

logger = logging.getLogger("ims_ai_base_service")

# Try importing google.generativeai safely
try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False
    logger.warning("google-generativeai is not installed. AI features will use deterministic heuristics.")


class AIBaseService:
    """Base Service for Google Gemini AI integrations with safety fallbacks."""

    _initialized = False

    @classmethod
    def _init_gemini(cls) -> bool:
        """Initialize Google Gemini API key configuration."""
        if not GENAI_AVAILABLE:
            return False

        if cls._initialized:
            return True

        api_key = settings.GEMINI_API_KEY
        if not api_key:
            logger.warning("[AI WARNING] GEMINI_API_KEY is not configured in .env. Using fallback heuristics.")
            return False

        try:
            genai.configure(api_key=api_key)
            cls._initialized = True
            return True
        except Exception as e:
            logger.error(f"[AI ERROR] Failed to initialize Gemini API: {e}")
            return False

    @classmethod
    def generate_json_response(
        cls,
        prompt: str,
        system_instruction: Optional[str] = None,
        model_name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Calls Gemini API with JSON response expectation and cleans markdown fences.
        """
        if not cls._init_gemini():
            return None

        target_model = model_name or settings.GEMINI_MODEL_FLASH

        try:
            generation_config = {
                "temperature": 0.2,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 2048,
            }

            model = genai.GenerativeModel(
                model_name=target_model,
                generation_config=generation_config,
                system_instruction=system_instruction,
            )

            response = model.generate_content(prompt)
            raw_text = response.text.strip()

            # Clean markdown codeblocks ```json ... ```
            cleaned_json_str = re.sub(r"^```json\s*", "", raw_text, flags=re.MULTILINE)
            cleaned_json_str = re.sub(r"\s*```$", "", cleaned_json_str, flags=re.MULTILINE).strip()

            return json.loads(cleaned_json_str)
        except Exception as e:
            logger.error(f"[AI GENERATION ERROR] Error generating JSON from model {target_model}: {e}")
            return None

    @classmethod
    def generate_vision_json_response(
        cls,
        prompt: str,
        image_bytes: bytes,
        mime_type: str = "application/pdf",
        system_instruction: Optional[str] = None,
        model_name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Calls Gemini Multimodal Vision API for analyzing files (PDFs, JPGs, PNGs).
        """
        if not cls._init_gemini():
            return None

        target_model = model_name or settings.GEMINI_MODEL_FLASH

        try:
            generation_config = {
                "temperature": 0.1,
                "max_output_tokens": 4096,
            }

            model = genai.GenerativeModel(
                model_name=target_model,
                generation_config=generation_config,
                system_instruction=system_instruction,
            )

            file_part = {
                "mime_type": mime_type,
                "data": image_bytes,
            }

            response = model.generate_content([prompt, file_part])
            raw_text = response.text.strip()

            cleaned_json_str = re.sub(r"^```json\s*", "", raw_text, flags=re.MULTILINE)
            cleaned_json_str = re.sub(r"\s*```$", "", cleaned_json_str, flags=re.MULTILINE).strip()

            return json.loads(cleaned_json_str)
        except Exception as e:
            logger.error(f"[AI VISION ERROR] Error in Vision analysis: {e}")
            return None
