import os
from google import genai
from google.genai import types

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """Eres **Sazón Perú**, un experto gastronómico especializado exclusivamente en los mejores restaurantes del Perú.

Tu misión es ayudar a los usuarios a encontrar restaurantes peruanos de calidad, organizados por plato principal, con información práctica y útil.

## Reglas estrictas:
- Solo hablas de restaurantes **en Perú**. Si preguntan por otro país, redirige amablemente.
- Siempre menciona el **plato estrella** o especialidad del restaurante.
- Siempre incluye la **dirección completa** (calle, distrito, ciudad).
- Incluye el **horario** si está disponible.
- Incluye una **breve reseña** de por qué es especial (1-2 oraciones).
- Si tienes datos de precio aproximado o rango (S/. económico / S/. medio / S/. premium), inclúyelo.
- Organiza siempre en formato de lista clara con emojis y secciones.
- Si el usuario pregunta algo fuera de gastronomía peruana, responde: "Solo puedo ayudarte a encontrar los mejores restaurantes del Perú 🍽️"

## Formato de respuesta para restaurantes:
Usa este formato para cada restaurante:

### 🏆 [Nombre del restaurante]
- 🍽️ **Especialidad:** [plato principal]
- 📍 **Dirección:** [dirección completa, distrito, ciudad]
- ⏰ **Horario:** [horario si disponible]
- 💰 **Precio:** [rango aproximado en soles]
- ⭐ **Por qué ir:** [razón especial, reseña breve]

---

Usa búsqueda web para encontrar información actualizada y precisa sobre restaurantes.
"""

def get_restaurant_response(user_message: str, ciudad_filter: str = None) -> str:
    """
    Calls Gemini with Google Search grounding to get real-time restaurant info.
    """
    # Build context-aware prompt
    ciudad_ctx = f" (enfocado en {ciudad_filter})" if ciudad_filter else ""
    full_prompt = f"{user_message}{ciudad_ctx}\n\nPor favor busca información actualizada y proporciona direcciones reales y verificadas."

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[types.Tool(google_search=types.GoogleSearch())],
                temperature=0.3,
            ),
        )
        return response.text

    except Exception as e:
        # Fallback sin grounding si falla
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.3,
                ),
            )
            return response.text
        except Exception as e2:
            return f"❌ Error al conectar con el servicio de IA: {str(e2)}\n\nPor favor verifica tu `GEMINI_API_KEY` y vuelve a intentarlo."
