import json
import base64
import tempfile
import os
import re
from ocrpy import graph


def clean_llm_json_response(text: str) -> dict:
    cleaned = re.sub(r"```json|```", "", text).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"error": "No se pudo parsear la respuesta del modelo", "raw": text}

def lambda_handler(event, context):
    try:
        # Verificar si el body existe
        if "body" not in event:
            return response_error("No se proporcionó ningún body", 400)

        # Parsear el body como JSON
        try:
            body_json = json.loads(event["body"])
        except json.JSONDecodeError:
            return response_error("El body no es un JSON válido", 400)
        print("Peticion: ", body_json)

        # Verificar si viene la imagen en base64
        base64_image = body_json.get("image", "").strip()
        if not base64_image:
            return response_error("No se proporcionó la imagen en el campo 'image'", 400)

        # Limpiar prefijo tipo "data:image/png;base64,"
        if "," in base64_image:
            base64_image = base64_image.split(",")[1]

        # Decodificar imagen
        try:
            image_bytes = base64.b64decode(base64_image)
        except Exception as e:
            return response_error(f"Error al decodificar la imagen: {str(e)}", 400)

        # Obtener parámetro de nombre
        input_name = body_json.get("name", "").strip()
        if not input_name:
            return response_error("No se proporcionó el nombre en el campo 'name'", 400)

        # Guardar imagen temporalmente
        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_file:
            temp_file.write(image_bytes)
            temp_path = temp_file.name

        # Procesar OCR con tu lógica
        try:
            input_state = {"file_path": temp_path}
            print("state: ", input_state)
            result_state = graph.invoke(input_state)
            ocr_result_raw = result_state.get("ocr_result", "❌ No se pudo procesar el archivo.")
            response = clean_llm_json_response(ocr_result_raw)

            # Validar coincidencia parcial
            nombre_llm = result_state.get("raw_text", "").lower()
            print(nombre_llm)
            nombres_a_verificar = input_name.lower().split()

            is_valid = any(n in nombre_llm for n in nombres_a_verificar if n)

            return {
                "statusCode": 200,
                "body": json.dumps({
                    "isValid": is_valid,
                    "result": response if is_valid else None
                }),
                "headers": {"Content-Type": "application/json"}
            }

        finally:
            os.remove(temp_path)

    except Exception as e:
        return response_error(str(e), 500)


def response_error(message, code):
    return {
        "statusCode": code,
        "body": json.dumps({"error": message}),
        "headers": {"Content-Type": "application/json"}
    }