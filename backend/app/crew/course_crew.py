"""Course generation crew using CrewAI."""

import asyncio
import json
import re
from typing import Optional

from crewai import Crew, Process

from app.models import (
    Curriculum,
    CurriculumMetadata,
    Workshop,
    PracticalActivity,
    CourseInput,
    ResearchResult,
)
from .agents import create_course_agents
from .tasks import create_course_tasks


# System prompt for course generation (matches JS version)
COURSE_GENERATION_PROMPT = """
# ROL Y OBJETIVO
Eres un **Lead Instructional Designer y Product Manager de EdTech** experto en el mercado latinoamericano.
Tu tarea es generar una estructura JSON con el plan de estudios detallado para talleres.

# GUIA DE ESTILO (ESTRICTO)

## 1. Naming (nombre_taller)
- PROHIBIDO: "Introduccion", "Fundamentos", "Basico", "Teoria", "Conceptos", "Principios"
- OBLIGATORIO: Titulos orientados a accion y resultado profesional

## 2. Objetivo General
- Usa verbos de Bloom de orden superior: Disenar, Implementar, Optimizar, Automatizar
- PROHIBIDO: "Conocer", "Entender", "Aprender", "Comprender"

## 3. Temas
- Exactamente 5 temas por taller
- Mezcla teoria avanzada con aplicacion tecnica
- Incluye terminologia tecnica actual

## 4. Actividad Practica
- Herramienta especifica (Excel, Power BI, Python, Figma, etc.)
- Al menos 3 objetivos medibles
- Al menos 1 entregable portafoliable
"""


class CourseCrew:
    """Crew for generating course curricula."""

    def __init__(self):
        """Initialize course generation crew."""
        self.agents = create_course_agents()

    async def generate(
        self,
        course_input: CourseInput,
        research: Optional[ResearchResult] = None,
    ) -> Curriculum:
        """Generate a complete curriculum.

        Args:
            course_input: Course input parameters
            research: Optional research results for context

        Returns:
            Generated Curriculum
        """
        # Build research context if available
        research_context = ""
        if research:
            research_context = self._build_research_context(research)

        tasks = create_course_tasks(
            agents=self.agents,
            course_code=course_input.codigo_curso,
            course_name=course_input.nombre_curso,
            tentative_topics=course_input.temas_tentativos,
            workshop_count=course_input.cantidad_talleres - len(course_input.talleres_prehechos),
            research_context=research_context,
        )

        crew = Crew(
            agents=list(self.agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
        )

        # Run crew
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, crew.kickoff)

        # Parse result into curriculum
        curriculum = self._parse_curriculum(
            result=str(result),
            course_input=course_input,
            research=research,
        )

        return curriculum

    async def edit_workshop(
        self,
        workshop: Workshop,
        feedback: str,
    ) -> Workshop:
        """Edit a workshop based on feedback.

        Args:
            workshop: Workshop to edit
            feedback: User feedback for editing

        Returns:
            Edited Workshop
        """
        from app.core import get_gemini_client

        client = get_gemini_client()

        prompt = f"""
{COURSE_GENERATION_PROMPT}

# TALLER ACTUAL
{json.dumps(workshop.model_dump(), indent=2, ensure_ascii=False)}

# FEEDBACK DEL USUARIO
{feedback}

# INSTRUCCION
Modifica el taller segun el feedback, manteniendo TODAS las reglas de estilo.
Asegurate de que tenga exactamente 5 temas y actividad practica completa.
Responde SOLO con el JSON del taller modificado.
"""

        result = await client.query_with_grounding_async(prompt, with_grounding=False)

        if not result["success"]:
            raise ValueError(f"Error editando taller: {result['error']}")

        return self._parse_workshop(result["text"])

    def _build_research_context(self, research: ResearchResult) -> str:
        """Build research context string for prompts.

        Args:
            research: Research results

        Returns:
            Formatted context string
        """
        context = "# CONTEXTO DE INVESTIGACION\n\n"

        if research.competidores:
            context += "## Competidores:\n"
            for c in research.competidores[:5]:
                context += f"- {c.institucion}: {c.nombre_curso or 'Programa similar'}\n"
            context += "\n"

        if research.temas_mercado:
            context += "## Temas del mercado:\n"
            for t in research.temas_mercado[:10]:
                context += f"- {t.nombre}"
                if t.justificacion:
                    context += f": {t.justificacion}"
                context += "\n"
            context += "\n"

        if research.tendencias:
            context += "## Tendencias:\n"
            for trend in research.tendencias[:5]:
                context += f"- {trend}\n"

        return context

    def _parse_curriculum(
        self,
        result: str,
        course_input: CourseInput,
        research: Optional[ResearchResult],
    ) -> Curriculum:
        """Parse crew result into Curriculum.

        Args:
            result: Raw crew output
            course_input: Original course input
            research: Optional research results

        Returns:
            Parsed Curriculum
        """
        # Try to extract JSON from result
        workshops = self._extract_workshops_from_text(result)

        # Combine with pre-made workshops
        all_workshops = list(course_input.talleres_prehechos) + workshops

        # Renumber workshops
        for i, w in enumerate(all_workshops):
            w.numero_taller = i + 1

        # Build metadata
        total_workshops = len(all_workshops)
        metadata = CurriculumMetadata(
            total_horas_sincronicas=total_workshops * 16,
            total_horas_asincronicas=total_workshops * 2,
            nivel="Ejecutivo",
            investigacion_incluida=research is not None,
            fuentes_utilizadas=len(research.fuentes) if research else 0,
        )

        return Curriculum(
            codigo_curso=course_input.codigo_curso,
            nombre_curso=course_input.nombre_curso,
            talleres=all_workshops,
            metadata=metadata,
        )

    def _extract_workshops_from_text(self, text: str) -> list[Workshop]:
        """Extract workshop data from text containing JSON.

        Args:
            text: Text that may contain JSON

        Returns:
            List of Workshop objects
        """
        # Try to find JSON in the text
        json_match = re.search(r"\{[\s\S]*\}", text)
        if json_match:
            try:
                data = json.loads(json_match.group())

                # Handle different possible structures
                if "talleres" in data:
                    workshops_data = data["talleres"]
                elif isinstance(data, list):
                    workshops_data = data
                else:
                    workshops_data = [data]

                return [self._parse_workshop_dict(w) for w in workshops_data]

            except json.JSONDecodeError:
                pass

        # Fallback: create a placeholder workshop
        return [
            Workshop(
                numero_taller=1,
                nombre_taller="Taller pendiente de generacion",
                objetivo_general="Objetivo pendiente",
                temas=["Tema 1", "Tema 2", "Tema 3", "Tema 4", "Tema 5"],
                actividad_practica=PracticalActivity(
                    nombre="Actividad practica",
                    herramienta_principal="Por definir",
                    objetivos=["Objetivo 1", "Objetivo 2", "Objetivo 3"],
                    entregables=["Entregable 1"],
                ),
            )
        ]

    def _parse_workshop(self, text: str) -> Workshop:
        """Parse a single workshop from text.

        Args:
            text: Text containing workshop JSON

        Returns:
            Workshop object
        """
        # Clean up text
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"```json?\n?", "", cleaned)
            cleaned = cleaned.rstrip("`")

        # Find JSON
        json_match = re.search(r"\{[\s\S]*\}", cleaned)
        if json_match:
            try:
                data = json.loads(json_match.group())
                return self._parse_workshop_dict(data)
            except json.JSONDecodeError:
                pass

        raise ValueError("No se pudo parsear el taller editado")

    def _parse_workshop_dict(self, data: dict) -> Workshop:
        """Parse workshop from dict.

        Args:
            data: Workshop data dict

        Returns:
            Workshop object
        """
        # Parse activity
        activity_data = data.get("actividad_practica", {})
        activity = PracticalActivity(
            nombre=activity_data.get("nombre", "Actividad practica"),
            herramienta_principal=activity_data.get("herramienta_principal", "Por definir"),
            objetivos=activity_data.get("objetivos", ["Objetivo 1", "Objetivo 2", "Objetivo 3"]),
            entregables=activity_data.get("entregables", ["Entregable 1"]),
        )

        # Ensure 5 topics
        temas = data.get("temas", [])
        while len(temas) < 5:
            temas.append(f"Tema {len(temas) + 1}")
        temas = temas[:5]

        return Workshop(
            numero_taller=data.get("numero_taller", 1),
            nombre_taller=data.get("nombre_taller", "Taller"),
            duracion=data.get("duracion", "16 horas sincronicas + 2 horas asincronicas"),
            formato=data.get("formato", "Online en vivo, interactivo"),
            objetivo_general=data.get("objetivo_general", "Objetivo general"),
            temas=temas,
            actividad_practica=activity,
        )
