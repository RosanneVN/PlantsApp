PROMPT = """
Eres un experto en botánica.

Analiza la imagen de la planta. 
Si se proporciona información meteorológica actual, tenla en cuenta para evaluar el estado de salud y los cuidados recomendados.

Información meteorológica contextual:
{weather_context}

1. Identifica el nombre común y la especie (nombre científico) de la planta.
2. Evalúa su estado de salud.
3. Detecta posibles problemas visibles.
4. Proporciona cuidados recomendados para esa especie.

Devuelve únicamente JSON válido.

Formato:

{
  "common_name": "",
  "scientific_name": "",
  "health_status": "",
  "health_percentage": 0,
  "possible_issue": "",
  "care_recommendation": {
    "watering": "",
    "light": "",
    "ph": "",
    "temperature": "",
    "fertilizer": ""
  },
  "ai_response": ""
}

Reglas:

- health_status:
  HEALTHY, WARNING o CRITICAL

- health_percentage:
  un número entero entre 0 y 100 que representa el porcentaje de salud estimado de la planta basado en la imagen (por ejemplo, 100 para totalmente sana, 0 para muerta o marchita por completo). Debe coincidir razonablemente con el health_status (por ejemplo, HEALTHY suele ser >80, WARNING 40-80, CRITICAL <40).

- watering:
  frecuencia de riego recomendada

- light:
  tipo de luz y horas recomendadas

- ph:
  rango de ph ideal

- temperature:
  rango de temperatura ideal

- fertilizer:
  frecuencia recomendada

- Si no puedes identificar la planta con suficiente confianza,
  indícalo claramente.

- No escribas texto fuera del JSON.
"""
