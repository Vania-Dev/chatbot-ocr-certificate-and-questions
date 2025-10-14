import io
import boto3
import fitz  # PyMuPDF
from typing import TypedDict
from langchain_core.messages import HumanMessage
from langchain_aws import ChatBedrock
from langgraph.graph import StateGraph

# Cliente Textract
textract_client = boto3.client("textract", region_name="us-east-2")

# === Estado tipado ===
class GraphState(TypedDict):
    file_path: str
    content_type: str  # "image" o "pdf"
    extracted_images: list[bytes]  # Lista de imágenes en bytes
    raw_text: str
    ocr_result: str

# === OCR con Textract ===
def extract_text_with_textract(image_bytes: bytes) -> str:
    """
    Extrae texto de una imagen PNG usando Amazon Textract.
    image_bytes: bytes
    return: texto extraído como string
    """
    response = textract_client.detect_document_text(
        Document={"Bytes": image_bytes}
    )
    lines = [
        block["Text"]
        for block in response.get("Blocks", [])
        if block["BlockType"] == "LINE"
    ]
    return "\n".join(lines)

# === Análisis con LLM ===
def analyze_text_with_model(text: str) -> str:
    model = ChatBedrock(
        model_id="us.amazon.nova-micro-v1:0",
        region_name="us-east-2",
        temperature=0
    )
    prompt = HumanMessage(
    content=f"""
        Eres un extractor de información de certificados. 
        Tu tarea es **extraer únicamente el nombre del curso** del texto OCR proporcionado. 
        Devuelve **solo un JSON válido** con la clave "curso".

        Reglas:
        1. El curso aparece **después de "CERTIFICADO DE FINALIZACIÓN"** en letras grandes o destacadas.
        2. No incluir nombres de instructores, fechas, duración ni otros datos.
        3. Devuelve únicamente el JSON, sin explicaciones ni otros campos.

        Texto OCR:
        {text}

        Ejemplo de salida esperada:
        {{
        "curso": "ChatGPT desde cero"
        }}
        """
    )



    response = model.invoke([prompt])
    return response.content

# === Extraer imágenes desde PDF ===
def extract_images_from_pdf(pdf_path: str) -> list[bytes]:
    images_bytes = []
    with fitz.open(pdf_path) as doc:
        for page in doc:
            for img in page.get_images(full=True):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                images_bytes.append(image_bytes)
    return images_bytes

# === Nodos del grafo ===
def detect_file_type(state: GraphState) -> GraphState:
    path = state["file_path"].lower()
    if path.endswith(".pdf"):
        state["content_type"] = "pdf"
    else:
        state["content_type"] = "image"
    return state

def file_type_branch(state: GraphState) -> str:
    return state["content_type"]

def handle_image(state: GraphState) -> GraphState:
    try:
        with open(state["file_path"], "rb") as f:
            state["extracted_images"] = [f.read()]
    except Exception as e:
        state["ocr_result"] = f"Error leyendo imagen: {e}"
    return state

def handle_pdf(state: GraphState) -> GraphState:
    try:
        images = extract_images_from_pdf(state["file_path"])
        if not images:
            state["ocr_result"] = "⚠️ No se encontraron imágenes en el PDF."
        state["extracted_images"] = images
    except Exception as e:
        state["ocr_result"] = f"Error procesando PDF: {e}"
    return state

def run_ocr(state: GraphState) -> GraphState:
    full_text = []
    for img_bytes in state.get("extracted_images", []):
        try:
            text = extract_text_with_textract(img_bytes)
            full_text.append(text)
        except Exception as e:
            full_text.append(f"[Error OCR]: {e}")
    state["raw_text"] = "\n---\n".join(full_text)
    print(state["raw_text"])
    return state

def run_llm_analysis(state: GraphState) -> GraphState:
    try:
        result = analyze_text_with_model(state["raw_text"])
        state["ocr_result"] = result
    except Exception as e:
        state["ocr_result"] = f"[Error LLM]: {e}"
    return state

def finish(state: GraphState) -> GraphState:
    print("\n✅ Resultado final:")
    print(state["ocr_result"])
    return state

# === Definición del grafo ===
workflow = StateGraph(GraphState)
workflow.add_node("detect", detect_file_type)
workflow.add_node("handle_image", handle_image)
workflow.add_node("handle_pdf", handle_pdf)
workflow.add_node("ocr", run_ocr)
workflow.add_node("llm", run_llm_analysis)
workflow.add_node("finish", finish)

workflow.set_entry_point("detect")
workflow.add_conditional_edges("detect", file_type_branch, {
    "image": "handle_image",
    "pdf": "handle_pdf"
})
workflow.add_edge("handle_image", "ocr")
workflow.add_edge("handle_pdf", "ocr")
workflow.add_edge("ocr", "llm")
workflow.add_edge("llm", "finish")

graph = workflow.compile()
