import json
import re
from langchain_aws import ChatBedrock
from langchain_core.messages import HumanMessage

MODEL_ID = "us.amazon.nova-micro-v1:0"  # Cambia por el modelo de Bedrock que prefieras
REGION = "us-east-2"  # Cambia según tu región

def clean_json_block(text: str) -> str:
    """
    Extrae el contenido JSON desde un bloque con triple backticks, si existe.
    """
    match = re.search(r"```json\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()

def generate_question_with_options(course: str) -> list:
    # Inicializar el modelo de Bedrock
    model = ChatBedrock(
        model_id=MODEL_ID,
        region_name=REGION,
        provider="amazon",
        temperature=0.3
    )

    prompt = HumanMessage(
        content=f"""
        Actúa como generador de preguntas de opción múltiple para un cuestionario básico del curso: "{course}".

        Crea exactamente **3 preguntas diferentes**, claras y concisas, cada una con 4 opciones de respuesta. De esas 4 opciones:
        - **1 debe ser la correcta**
        - **3 deben ser incorrectas**, pero creíbles (distractores).

        El formato de salida debe ser un **array JSON** con 3 elementos. Cada uno debe tener la siguiente estructura:

        {{
        "question": "Texto de la pregunta",
        "options": [
            "A) Opción A",
            "B) Opción B",
            "C) Opción C",
            "D) Opción D"
        ],
        "answer": "La letra de la opción correcta (Ej: B)"
        }}

        No incluyas ningún texto adicional ni explicación. Solo devuelve el JSON válido.
        """
    )

    # Ejecutar el modelo
    response = model.invoke([prompt])
    content = clean_json_block(response.content)

    # Intentar parsear el resultado
    try:
        return json.loads(content)
    except Exception:
        return {
            "error": "La respuesta del modelo no se pudo parsear como JSON.",
            "raw_response": response.content
        }