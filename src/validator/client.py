from google import genai
from google.genai import types
from google.genai.errors import ServerError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from validator.config import GOOGLE_API_KEY, MODEL_NAME, carregar_system_prompt

_client = genai.Client(api_key=GOOGLE_API_KEY)

@retry(
    retry=retry_if_exception_type(ServerError),
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=4, max=30),
    reraise=True,
)
def chamar_modelo(requisito: str) -> str:
    system_prompt = carregar_system_prompt()

    response = _client.models.generate_content(
        model=MODEL_NAME,
        contents=requisito,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.2,
            max_output_tokens=1500,
            response_mime_type="application/json",
        ),
    )

    return response.text