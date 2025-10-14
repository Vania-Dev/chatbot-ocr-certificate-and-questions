import json
from quiz import generate_question_with_options

COURSES = {
    "1": "Amenazas digitales y seguridad de la información: Este curso aborda los riesgos y amenazas cibernéticas más comunes que afectan la integridad de los sistemas informáticos. Además, enseña estrategias para proteger la información sensible, prevenir ataques y garantizar la seguridad digital en entornos corporativos o gubernamentales.",
    "2": "Ciencias del Comportamiento en el Combate a la Corrupción: A través de este curso, se explora cómo las ciencias del comportamiento pueden ayudar a entender y combatir la corrupción. Analiza las motivaciones humanas y las dinámicas sociales que favorecen la corrupción, y ofrece herramientas para intervenir de manera efectiva.",
    "3": "Nuevo paradigma de los OIC (Órganos Internos de Control): Este curso proporciona una comprensión de los nuevos enfoques y roles de los Órganos Internos de Control dentro de las instituciones públicas. Se profundiza en cómo estos órganos deben adaptarse a los cambios normativos y fortalecer la vigilancia para prevenir actos de corrupción.",
    "4": "Ética e integridad pública para un buen gobierno (México): Un curso centrado en los principios éticos y las prácticas de integridad dentro de la administración pública mexicana. Estudia cómo aplicar estos principios para promover la transparencia, la confianza y la rendición de cuentas en el gobierno.",
    "5": "Introducción a la Administración Pública Federal (México): En este curso se ofrece una visión general de cómo funciona la administración pública en el contexto federal de México. Se exploran las estructuras gubernamentales, los procesos administrativos y la interacción entre las diferentes dependencias del gobierno federal.",
    "6": "Introducción a los proyectos de investigación: Este curso está diseñado para quienes desean aprender los fundamentos de la investigación académica y profesional. Enseña cómo formular problemas de investigación, diseñar metodologías apropiadas y estructurar proyectos de investigación de manera efectiva.",
    "7": "Elementos para combatir el cohecho internacional: Enfocado en la prevención del cohecho internacional, este curso profundiza en las prácticas ilegales de soborno entre empresas y gobiernos a nivel global. Se analizan políticas y estrategias para prevenir y sancionar este tipo de corrupción en el ámbito internacional.",
    "8": "Introducción al Sistema Nacional Anticorrupción: Este curso explora la estructura y el funcionamiento del Sistema Nacional Anticorrupción en México. Se revisan los mecanismos de control y las instituciones encargadas de prevenir, sancionar y erradicar la corrupción en todos los niveles del gobierno.",
    "9": "Espacios laborales libres de violencia: Un curso dirigido a crear y mantener ambientes laborales seguros, inclusivos y libres de violencia. Se abordan estrategias para prevenir la violencia en el trabajo, promover la equidad de género y fomentar el respeto mutuo entre los empleados.",
    "10": "Evaluación del desempeño del personal operativo: Este curso se centra en las técnicas y herramientas para evaluar el desempeño de los trabajadores en roles operativos. Examina los métodos de evaluación, cómo establecer indicadores de rendimiento y cómo usar los resultados para mejorar la eficiencia y productividad.",
}


def lambda_handler(event, context):
    try:
        # Verificar si hay cuerpo
        if "body" not in event or not event["body"]:
            return response_error("El campo 'course' es requerido", 400)

        # Convertir el body a diccionario (puede venir como JSON string)
        try:
            body = json.loads(event["body"])
        except json.JSONDecodeError:
            return response_error("Formato JSON inválido", 400)

        course_id = body.get("courseId")
        if not course_id:
            return response_error("El campo 'courseId' es requerido", 400)
        
        course_details = COURSES.get(course_id, None)
        if not course_details:
            return response_error("El curso brindado no es valido", 400)

        # Llamar a la lógica principal
        result = generate_question_with_options(course_details)

        return {
            "statusCode": 200,
            "body": json.dumps(result, ensure_ascii=False),
            "headers": {"Content-Type": "application/json"}
        }

    except Exception as e:
        return response_error(str(e), 500)


def response_error(message, code):
    return {
        "statusCode": code,
        "body": json.dumps({"error": message}, ensure_ascii=False),
        "headers": {"Content-Type": "application/json"}
    }
