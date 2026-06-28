"""AI service for processing OCR text using Ollama LLM"""
import logging
import json
import re
from typing import Dict, Any, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT


logger = logging.getLogger(__name__)


class AIService:
    """Handles AI processing using Ollama LLM"""
    
    def __init__(
        self,
        base_url: str = OLLAMA_BASE_URL,
        model: str = OLLAMA_MODEL,
        timeout: int = OLLAMA_TIMEOUT
    ):
        """
        Initialize AI service with Ollama
        
        Args:
            base_url: URL of the Ollama server
            model: Model name to use
            timeout: Request timeout in seconds
        """
        self.base_url = base_url
        self.model = model
        self.timeout = timeout
        self.session = self._create_session()
        
        logger.info(f"AI service initialized with model: {model} at {base_url}")
    
    def _create_session(self) -> requests.Session:
        """Create session with retry strategy"""
        session = requests.Session()
        
        # Set up retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def extract_structured_data(
        self,
        text: str,
        custom_prompt: Optional[str] = None,
        schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Send OCR text to Ollama and extract structured JSON data
        
        Args:
            text: Raw text from OCR
            custom_prompt: Custom prompt to guide extraction
            schema: Optional JSON schema to guide the extraction
        
        Returns:
            Structured JSON data extracted from the text
        
        Raises:
            ConnectionError: If cannot connect to Ollama
            ValueError: If model returns invalid JSON
        """
        prompt = self._build_prompt(text, custom_prompt, schema)
        
        try:
            logger.debug(f"Sending request to Ollama model: {self.model}")
            
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.3  # Lower temperature for more consistent JSON
                },
                timeout=self.timeout
            )
            
            response.raise_for_status()
            result = response.json()
            response_text = result.get("response", "")
            
            logger.debug(f"Ollama response received, length: {len(response_text)}")
            
            # Extract and parse JSON from response
            structured_data = self._parse_response(response_text)
            
            return structured_data
        
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Failed to connect to Ollama at {self.base_url}: {e}")
            raise ConnectionError(f"Cannot connect to Ollama server: {str(e)}")
        except requests.exceptions.Timeout as e:
            logger.error(f"Request to Ollama timed out: {e}")
            raise TimeoutError(f"Ollama request timed out after {self.timeout} seconds")
        except requests.exceptions.RequestException as e:
            logger.error(f"Error communicating with Ollama: {e}")
            raise Exception(f"Failed to communicate with Ollama: {str(e)}")
    
    def _build_prompt(
        self,
        text: str,
        custom_prompt: Optional[str] = None,
        schema: Optional[Dict[str, Any]] = None
    ) -> str:
        """Build a prompt for the LLM"""
        if custom_prompt:
            prompt = custom_prompt
        else:
            prompt = "Extract structured data from the following text and return ONLY valid JSON, no additional text.\n\n"
        
        prompt += f"Text:\n{text}\n\n"
        
        if schema:
            prompt += f"Expected JSON schema:\n{json.dumps(schema, indent=2)}\n\n"
        
        prompt += "Return ONLY valid JSON, no additional text. If you cannot extract structured data, return an empty JSON object {}."
        
        return prompt
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse JSON from LLM response with robust error handling
        
        Args:
            response_text: Raw response from Ollama
        
        Returns:
            Parsed JSON dictionary
        """
        # First, try to parse the entire response
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass
        
        # Try to find JSON object in the response
        json_objects = self._extract_json_from_text(response_text)
        
        if json_objects:
            # Return the first (usually the most complete) JSON object
            try:
                return json.loads(json_objects[0])
            except json.JSONDecodeError:
                pass
        
        # If still no valid JSON, try to parse as best as possible
        cleaned = self._clean_invalid_json(response_text)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass
        
        # Last resort: return empty object with extracted text
        logger.warning("Could not extract valid JSON from Ollama response, returning text as fallback")
        return {
            "extracted_text": response_text,
            "parse_error": True
        }
    
    @staticmethod
    def _extract_json_from_text(text: str) -> list:
        """Extract JSON objects from text"""
        # Match complete JSON objects
        pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        matches = re.findall(pattern, text, re.DOTALL)
        return matches
    
    @staticmethod
    def _clean_invalid_json(text: str) -> str:
        """
        Attempt to clean and fix common JSON errors
        
        Args:
            text: Potentially invalid JSON
        
        Returns:
            Cleaned JSON string
        """
        # Remove leading/trailing whitespace and markdown code blocks
        text = text.strip()
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'```\s*$', '', text)
        text = re.sub(r'^```\s*', '', text)
        
        # Try to extract the main JSON object
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        
        if start_idx >= 0 and end_idx > start_idx:
            text = text[start_idx:end_idx + 1]
        
        # Fix common issues
        # Remove trailing commas before } or ]
        text = re.sub(r',(\s*[}\]])', r'\1', text)
        
        # Fix unquoted keys (this is risky but better than nothing)
        text = re.sub(r'(\{|,)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', text)
        
        return text
    
    def check_connection(self) -> bool:
        """
        Check if Ollama server is reachable
        
        Returns:
            True if server is reachable, False otherwise
        """
        try:
            response = self.session.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Connection check failed: {e}")
            return False
    
    def get_available_models(self) -> list:
        """
        Get list of available models on Ollama server
        
        Returns:
            List of model names
        """
        try:
            response = self.session.get(
                f"{self.base_url}/api/tags",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            models = data.get("models", [])
            return [model["name"] for model in models]
        except Exception as e:
            logger.error(f"Failed to get available models: {e}")
            return []


# Initialize global AI service instance
ai_service = AIService(
    base_url=OLLAMA_BASE_URL,
    model=OLLAMA_MODEL,
    timeout=OLLAMA_TIMEOUT
)
