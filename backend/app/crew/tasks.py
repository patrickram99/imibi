"""CrewAI task definitions for research and course generation."""

from crewai import Task, Agent


def create_research_tasks(
    agents: dict[str, Agent],
    course_name: str,
    tentative_topics: str,
    target_country: str = "LATAM",
) -> list[Task]:
    """Create tasks for market research.

    Args:
        agents: Dict of research agents
        course_name: Name of the course to research
        tentative_topics: Tentative topics for the course
        target_country: Target market region

    Returns:
        List of Task instances in execution order
    """

    # Task 1: Competitor Analysis
    competitor_task = Task(
        description=f"""
Investiga que instituciones ofrecen cursos similares a "{course_name}" en {target_country}.

BUSCA ESPECIFICAMENTE:
1. Universidades y escuelas de negocios (CENTRUM, ESAN, TEC de Monterrey, Universidad de los Andes, INCAE)
2. Plataformas EdTech (Platzi, Crehana, Coursera, Domestika, edX)
3. Bootcamps y academias especializadas

PARA CADA COMPETIDOR, PROPORCIONA:
- Institucion: nombre completo
- Curso: nombre exacto del programa
- Duracion: horas/semanas/meses
- Precio: en USD o moneda local si disponible
- URL: enlace directo al programa

Busca al menos 5-8 programas similares, incluyendo presenciales y online.
        """,
        expected_output="""
Lista estructurada de competidores con formato:
1. [Institucion]
   - Curso: [nombre]
   - Duracion: [tiempo]
   - Precio: [monto]
   - URL: [enlace]
...
        """,
        agent=agents["competitor_analyst"],
    )

    # Task 2: Content Analysis
    content_task = Task(
        description=f"""
Basandote en el analisis de competidores y los temas tentativos propuestos: "{tentative_topics}",
investiga que temas especificos estan incluyendo los lideres del mercado.

ANALIZA:
1. Que modulos/temas son estandar en la industria
2. Que temas innovadores o de vanguardia estan incorporando
3. Que herramientas o software incluyen en la practica
4. Que certificaciones o metodologias mencionan

Busca terminos tecnicos actuales relevantes (buzzwords: ESG, AI/ML, Agile, DevOps, Design Thinking, etc.).

IMPORTANTE: Proporciona 10-15 temas recomendados con justificacion.
        """,
        expected_output="""
Lista de temas recomendados:
1. [Tema]: [Justificacion] - Frecuencia: [Alta/Media/Baja]
2. [Tema]: [Justificacion] - Frecuencia: [Alta/Media/Baja]
...
        """,
        agent=agents["content_analyst"],
        context=[competitor_task],
    )

    # Task 3: Trends Analysis
    trends_task = Task(
        description=f"""
Investiga las tendencias actuales 2024-2025 relevantes para "{course_name}":

1. METODOLOGIAS DE ENSENANZA en auge:
   - Que formatos estan ganando traccion (microlearning, gamificacion, AI-assisted, cohort-based)

2. DEMANDA DEL MERCADO LABORAL:
   - Que habilidades relacionadas estan buscando los empleadores

3. DIFERENCIADORES COMPETITIVOS:
   - Que hacen los programas mas exitosos para destacar
   - Que certificaciones o partnerships valoran los estudiantes

4. FORMATOS Y PRECIOS:
   - Rangos de precios tipicos
   - Duraciones mas populares
        """,
        expected_output="""
Reporte de tendencias con secciones:
1. Metodologias: [lista de tendencias]
2. Demanda laboral: [habilidades clave]
3. Diferenciadores: [estrategias exitosas]
4. Formatos/Precios: [rangos y preferencias]
        """,
        agent=agents["trends_analyst"],
        context=[competitor_task, content_task],
    )

    # Task 4: Synthesis
    synthesis_task = Task(
        description="""
Consolida todos los hallazgos de la investigacion en un reporte ejecutivo estructurado.

El reporte debe incluir:
1. RESUMEN EJECUTIVO (3-5 puntos clave)
2. COMPETIDORES PRINCIPALES (tabla con los mas relevantes)
3. TEMAS RECOMENDADOS (priorizados por importancia)
4. TENDENCIAS CLAVE (con implicaciones para el diseno)
5. RECOMENDACIONES DE DIFERENCIACION

Este reporte sera usado directamente para disenar el curriculum.
        """,
        expected_output="""
REPORTE DE INVESTIGACION DE MERCADO
=====================================

1. RESUMEN EJECUTIVO
[bullets con insights clave]

2. COMPETIDORES PRINCIPALES
[tabla o lista estructurada]

3. TEMAS RECOMENDADOS
[lista priorizada con justificacion]

4. TENDENCIAS CLAVE
[tendencias con implicaciones]

5. RECOMENDACIONES
[como diferenciarse en el mercado]
        """,
        agent=agents["synthesis_agent"],
        context=[competitor_task, content_task, trends_task],
    )

    return [competitor_task, content_task, trends_task, synthesis_task]


def create_course_tasks(
    agents: dict[str, Agent],
    course_code: str,
    course_name: str,
    tentative_topics: str,
    workshop_count: int,
    research_context: str = "",
) -> list[Task]:
    """Create tasks for course generation.

    Args:
        agents: Dict of course generation agents
        course_code: Course code
        course_name: Course name
        tentative_topics: Tentative topics
        workshop_count: Number of workshops to generate
        research_context: Optional research results context

    Returns:
        List of Task instances in execution order
    """

    research_section = ""
    if research_context:
        research_section = f"""
CONTEXTO DE INVESTIGACION DE MERCADO:
{research_context}

Usa estos insights para hacer el curso mas competitivo y diferenciado.
"""

    # Task 1: Curriculum Design
    design_task = Task(
        description=f"""
Disena la estructura general del curso "{course_name}" (codigo: {course_code}).

REQUISITOS:
- Cantidad de talleres: {workshop_count}
- Temas tentativos: {tentative_topics}
{research_section}

ENTREGA:
- Nombre y enfoque de cada taller
- Secuencia logica de progresion
- Justificacion de la estructura
        """,
        expected_output="""
ESTRUCTURA DEL CURSO
====================
Taller 1: [Nombre] - [Enfoque]
Taller 2: [Nombre] - [Enfoque]
...

JUSTIFICACION:
[Explicacion de la secuencia y progresion]
        """,
        agent=agents["curriculum_designer"],
    )

    # Task 2: Workshop Development
    workshop_task = Task(
        description=f"""
Desarrolla el contenido detallado de cada taller siguiendo ESTRICTAMENTE las reglas de estilo IMB:

REGLAS DE NAMING (nombre_taller):
- PROHIBIDO: "Introduccion", "Fundamentos", "Basico", "Teoria", "Conceptos", "Principios"
- OBLIGATORIO: Titulos orientados a accion y resultado profesional

REGLAS DE OBJETIVO (objetivo_general):
- PROHIBIDO: "Conocer", "Entender", "Aprender", "Comprender"
- OBLIGATORIO: Verbos de Bloom de orden superior (Disenar, Implementar, Optimizar, Automatizar)

REGLAS DE TEMAS:
- Exactamente 5 temas por taller
- Mezcla teoria avanzada con aplicacion tecnica
- Incluye terminologia tecnica actual (buzzwords relevantes)

REGLAS DE ACTIVIDAD PRACTICA:
- Herramienta especifica (Excel, Power BI, Python, Figma, etc.)
- Al menos 3 objetivos medibles
- Al menos 1 entregable portafoliable

FORMATO DE SALIDA: JSON con estructura:
{{
  "talleres": [
    {{
      "numero_taller": 1,
      "nombre_taller": "...",
      "duracion": "16 horas sincronicas + 2 horas asincronicas",
      "formato": "Online en vivo, interactivo, con simulaciones en [Herramienta]",
      "objetivo_general": "...",
      "temas": ["tema1", "tema2", "tema3", "tema4", "tema5"],
      "actividad_practica": {{
        "nombre": "...",
        "herramienta_principal": "...",
        "objetivos": ["obj1", "obj2", "obj3"],
        "entregables": ["entregable1"]
      }}
    }}
  ]
}}
        """,
        expected_output="JSON valido con el array de talleres completo",
        agent=agents["workshop_specialist"],
        context=[design_task],
    )

    # Task 3: Quality Validation
    validation_task = Task(
        description="""
Revisa cada taller generado y corrige cualquier violacion a las reglas de estilo IMB:

VERIFICAR:
1. Nombre del taller NO contiene palabras prohibidas
2. Objetivo usa verbos de Bloom de orden superior
3. Exactamente 5 temas por taller
4. Actividad practica tiene herramienta, 3+ objetivos, 1+ entregables

CORREGIR cualquier problema encontrado y devolver el JSON final corregido.
        """,
        expected_output="JSON final validado y corregido con todos los talleres",
        agent=agents["quality_validator"],
        context=[design_task, workshop_task],
    )

    return [design_task, workshop_task, validation_task]
