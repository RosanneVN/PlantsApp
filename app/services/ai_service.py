import os
import json
import httpx
from app.promps import PROMPT
from app.utils.utils import image_to_base64

def analyze_plant(image_path: str, weather_data: dict | None = None) -> dict:
    """
    Envía la imagen a OpenRouter usando el modelo mimo-v2.5 y el prompt botánico.
    Si se proporciona weather_data, se incluye en el prompt.
    Devuelve la respuesta estructurada de la IA como un diccionario.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "xiaomi/mimo-v2.5")

    if not api_key:
        return {
            "common_name": "No identificada",
            "scientific_name": "No identificada",
            "health_status": "WARNING",
            "health_percentage": None,
            "possible_issue": "API Key de OpenRouter no configurada",
            "care_recommendation": {
                "watering": "Por determinar",
                "light": "Por determinar",
                "ph": "Por determinar",
                "temperature": "Por determinar",
                "fertilizer": "Por determinar"
            },
            "ai_response": "Por favor, configura OPENROUTER_API_KEY en tu entorno."
        }

    # Detectar el tipo de imagen de forma simple
    ext = image_path.split('.')[-1].lower()
    mime_type = "image/png" if ext == "png" else "image/jpeg"

    try:
        # 1. Convertir imagen a base64
        image_base64 = image_to_base64(image_path)
        
        # 1.1 Preparar el texto del prompt con clima si existe
        weather_text = "No disponible"
        if weather_data:
            weather_text = json.dumps(weather_data, indent=2)
        
        full_prompt = PROMPT.replace("{weather_context}", weather_text)
        
        # 2. Realizar petición HTTPX a OpenRouter
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": full_prompt},
                        {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{image_base64}"}}
                    ]
                }
            ]
        }

        with httpx.Client() as client:
            response = client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=45.0
            )
            response.raise_for_status()
            ai_content = response.json()["choices"][0]["message"]["content"]
        
        if ai_content is None:
            return {
                "common_name": "No identificada",
                "scientific_name": "No identificada",
                "health_status": "WARNING",
                "health_percentage": None,
                "possible_issue": "El modelo no devolvió análisis de la imagen",
                "care_recommendation": {
                    "watering": "Por determinar",
                    "light": "Por determinar",
                    "ph": "Por determinar",
                    "temperature": "Por determinar",
                    "fertilizer": "Por determinar"
                },
                "ai_response": "El modelo no pudo analizar la imagen. Intenta con otra foto."
            }

        # 3. Extraer el bloque de JSON usando {} para mayor robustez
        start_idx = ai_content.find("{")
        end_idx = ai_content.rfind("}")
        if start_idx != -1 and end_idx != -1:
            clean_content = ai_content[start_idx:end_idx + 1]
        else:
            clean_content = ai_content.strip().replace("```json", "").replace("```", "").strip()
            
        return json.loads(clean_content)
        
    except Exception as e:
        return {
            "common_name": "Error de comunicación",
            "scientific_name": "Error de comunicación",
            "health_status": "WARNING",
            "health_percentage": None,
            "possible_issue": "No se pudo procesar la planta",
            "care_recommendation": {
                "watering": "Por determinar",
                "light": "Por determinar",
                "ph": "Por determinar",
                "temperature": "Por determinar",
                "fertilizer": "Por determinar"
            },
            "ai_response": f"Error en la llamada al modelo {model}: {str(e)}"
        }
