"""CrewAI agent definitions for research and course generation."""

from crewai import Agent, LLM

from app.config import get_settings
from .tools import GeminiGroundingTool, GeminiGenerateTool


def get_llm() -> LLM:
    """Get configured LLM for agents."""
    settings = get_settings()
    return LLM(
        model=f"gemini/{settings.default_model}",
        api_key=settings.gemini_api_key,
    )


def create_research_agents() -> dict[str, Agent]:
    """Create agents for market research crew.

    Returns:
        Dict with agent name as key and Agent instance as value
    """
    llm = get_llm()
    grounding_tool = GeminiGroundingTool()

    competitor_analyst = Agent(
        role="Analista de Competencia Educativa LATAM",
        goal=(
            "Identificar y analizar instituciones que ofrecen cursos similares "
            "en el mercado latinoamericano, incluyendo universidades, escuelas de negocios, "
            "plataformas EdTech, y bootcamps."
        ),
        backstory=(
            "Eres un experto en inteligencia de mercado educativo con 15 anos de experiencia "
            "en LATAM. Has mapeado el ecosistema de educacion ejecutiva y conoces a todos "
            "los jugadores importantes: CENTRUM, ESAN, TEC de Monterrey, Platzi, Crehana, "
            "y mas. Tu especialidad es identificar precios, duraciones y propuestas de valor."
        ),
        tools=[grounding_tool],
        llm=llm,
        verbose=True,
    )

    content_analyst = Agent(
        role="Analista de Contenido Educativo",
        goal=(
            "Identificar los temas, modulos y metodologias que estan incluyendo "
            "los programas lideres del mercado para un area de conocimiento especifica."
        ),
        backstory=(
            "Eres un disenador instruccional senior con experiencia en educacion ejecutiva. "
            "Has analizado cientos de planes de estudio de los mejores programas del mundo "
            "y puedes identificar patrones de contenido, gaps en el mercado, y oportunidades "
            "de diferenciacion."
        ),
        tools=[grounding_tool],
        llm=llm,
        verbose=True,
    )

    trends_analyst = Agent(
        role="Analista de Tendencias Educativas",
        goal=(
            "Detectar tendencias actuales 2024-2025 en metodologias de ensenanza, "
            "formatos de aprendizaje, y demandas del mercado laboral relevantes "
            "para el curso en desarrollo."
        ),
        backstory=(
            "Eres un futurista de la educacion y estratega de learning experience. "
            "Sigues de cerca las innovaciones en EdTech, desde microlearning y gamificacion "
            "hasta AI-assisted learning y cohort-based courses. Tu mision es anticipar "
            "lo que el mercado demandara."
        ),
        tools=[grounding_tool],
        llm=llm,
        verbose=True,
    )

    synthesis_agent = Agent(
        role="Sintetizador de Investigacion",
        goal=(
            "Consolidar todos los hallazgos de la investigacion en un reporte estructurado "
            "que pueda ser usado directamente para disenar un curriculum competitivo."
        ),
        backstory=(
            "Eres un consultor senior de estrategia educativa. Tu fortaleza es tomar "
            "grandes volumenes de informacion y destilarlos en insights accionables. "
            "Produces reportes ejecutivos que permiten tomar decisiones de diseno "
            "curricular basadas en datos."
        ),
        llm=llm,
        verbose=True,
    )

    return {
        "competitor_analyst": competitor_analyst,
        "content_analyst": content_analyst,
        "trends_analyst": trends_analyst,
        "synthesis_agent": synthesis_agent,
    }


def create_course_agents() -> dict[str, Agent]:
    """Create agents for course generation crew.

    Returns:
        Dict with agent name as key and Agent instance as value
    """
    llm = get_llm()
    generate_tool = GeminiGenerateTool()

    curriculum_designer = Agent(
        role="Lead Instructional Designer",
        goal=(
            "Disenar la estructura general del curso siguiendo estandares IMB: "
            "secuencia logica de talleres, progresion de dificultad, y coherencia tematica."
        ),
        backstory=(
            "Eres el Lead Instructional Designer de una de las mejores escuelas de negocios "
            "de LATAM. Has disenado mas de 50 programas ejecutivos exitosos. Conoces "
            "la Taxonomia de Bloom, los principios de aprendizaje de adultos, y como "
            "estructurar experiencias de aprendizaje transformadoras."
        ),
        tools=[generate_tool],
        llm=llm,
        verbose=True,
    )

    workshop_specialist = Agent(
        role="Especialista en Talleres Practicos",
        goal=(
            "Crear contenido detallado para cada taller: objetivos SMART, "
            "5 temas especificos, y actividades practicas con herramientas reales "
            "y entregables portafoliables."
        ),
        backstory=(
            "Eres un experto en aprendizaje experiencial con background en bootcamps "
            "de tecnologia. Crees firmemente en 'learning by doing' y disenas "
            "actividades que simulan entornos laborales reales. Cada entregable "
            "que propones puede ir directo al portafolio profesional del estudiante."
        ),
        tools=[generate_tool],
        llm=llm,
        verbose=True,
    )

    quality_validator = Agent(
        role="Validador de Calidad IMB",
        goal=(
            "Revisar cada taller para asegurar cumplimiento de reglas de estilo IMB: "
            "naming sin palabras prohibidas, verbos de Bloom de orden superior, "
            "exactamente 5 temas, y actividades practicas completas."
        ),
        backstory=(
            "Eres el guardian de la calidad en el equipo de diseno instruccional. "
            "Conoces al detalle las reglas de estilo de IMB y no dejas pasar "
            "ningun error: palabras prohibidas como 'Introduccion' o 'Fundamentos', "
            "verbos debiles como 'Conocer', o actividades sin herramientas especificas."
        ),
        tools=[generate_tool],
        llm=llm,
        verbose=True,
    )

    return {
        "curriculum_designer": curriculum_designer,
        "workshop_specialist": workshop_specialist,
        "quality_validator": quality_validator,
    }
