"""Research crew for market analysis using CrewAI."""

from typing import AsyncGenerator, Optional
import asyncio
import json
import re

from crewai import Crew, Process

from app.models import (
    ResearchResult,
    ResearchRequest,
    Competitor,
    MarketTopic,
    ResearchStats,
    GroundingSource,
)
from .agents import create_research_agents
from .tasks import create_research_tasks


class ResearchCrew:
    """Crew for executing market research with progress tracking."""

    def __init__(self):
        """Initialize the research crew."""
        self.agents = create_research_agents()

    async def execute(
        self,
        request: ResearchRequest,
    ) -> ResearchResult:
        """Execute full research synchronously.

        Args:
            request: Research request parameters

        Returns:
            Complete research results
        """
        tasks = create_research_tasks(
            agents=self.agents,
            course_name=request.nombre_curso,
            tentative_topics=request.temas_tentativos,
            target_country=request.pais_objetivo,
        )

        crew = Crew(
            agents=list(self.agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
        )

        # Run crew in thread pool to not block
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, crew.kickoff)

        return self._parse_crew_result(result)

    async def execute_with_progress(
        self,
        request: ResearchRequest,
    ) -> AsyncGenerator[dict, None]:
        """Execute research with progress events for SSE streaming.

        Args:
            request: Research request parameters

        Yields:
            Progress events and final result
        """
        phases = [
            ("competidores", "Analizando competidores en LATAM", 25),
            ("temas", "Identificando temas del mercado", 50),
            ("tendencias", "Detectando tendencias 2024-2025", 75),
            ("sintesis", "Sintetizando hallazgos", 95),
        ]

        tasks = create_research_tasks(
            agents=self.agents,
            course_name=request.nombre_curso,
            tentative_topics=request.temas_tentativos,
            target_country=request.pais_objetivo,
        )

        results_by_phase = {}

        for i, (phase_id, phase_message, progress) in enumerate(phases):
            # Emit progress event
            yield {
                "event": "progress",
                "phase": phase_id,
                "progress": progress,
                "message": phase_message,
            }

            # Execute single task
            task = tasks[i]
            crew = Crew(
                agents=[task.agent],
                tasks=[task],
                process=Process.sequential,
                verbose=True,
            )

            # Add context from previous tasks
            if i > 0:
                task.context = tasks[:i]

            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, crew.kickoff)
            results_by_phase[phase_id] = str(result)

            # Small delay to allow UI update
            await asyncio.sleep(0.1)

        # Parse and compile final results
        final_result = self._compile_results(results_by_phase)

        yield {
            "event": "complete",
            "progress": 100,
            "result": final_result.model_dump(),
        }

    def _parse_crew_result(self, result) -> ResearchResult:
        """Parse crew output into structured ResearchResult.

        Args:
            result: Raw crew output

        Returns:
            Structured ResearchResult
        """
        text = str(result)

        return ResearchResult(
            competidores=self._extract_competitors(text),
            temas_mercado=self._extract_topics(text),
            tendencias=self._extract_trends(text),
            fuentes=[],
            stats=ResearchStats(
                total_fuentes=0,
                competidores_encontrados=0,
                temas_identificados=0,
                tendencias_identificadas=0,
            ),
        )

    def _compile_results(self, results_by_phase: dict) -> ResearchResult:
        """Compile results from all phases.

        Args:
            results_by_phase: Dict of phase_id -> result text

        Returns:
            Compiled ResearchResult
        """
        competitors = self._extract_competitors(results_by_phase.get("competidores", ""))
        topics = self._extract_topics(results_by_phase.get("temas", ""))
        trends = self._extract_trends(results_by_phase.get("tendencias", ""))

        return ResearchResult(
            competidores=competitors,
            temas_mercado=topics,
            tendencias=trends,
            fuentes=[],
            stats=ResearchStats(
                total_fuentes=0,
                competidores_encontrados=len(competitors),
                temas_identificados=len(topics),
                tendencias_identificadas=len(trends),
            ),
        )

    def _extract_competitors(self, text: str) -> list[Competitor]:
        """Extract competitor information from text.

        Args:
            text: Raw text from competitor analysis

        Returns:
            List of Competitor objects
        """
        competitors = []
        lines = text.split("\n")
        current = {}

        known_institutions = [
            "CENTRUM", "ESAN", "TEC de Monterrey", "Platzi", "Coursera",
            "Universidad de los Andes", "INCAE", "Crehana", "Domestika",
            "edX", "UPC", "PUCP", "Universidad del Pacifico", "IPADE",
            "Universidad de Chile", "Udemy", "LinkedIn Learning",
        ]

        for line in lines:
            line = line.strip()
            if not line:
                if current.get("institucion"):
                    competitors.append(Competitor(**current))
                    current = {}
                continue

            lower = line.lower()

            if lower.startswith("institucion:") or lower.startswith("- institucion"):
                current["institucion"] = self._extract_value(line)
            elif lower.startswith("curso:") or lower.startswith("- curso"):
                current["nombre_curso"] = self._extract_value(line)
            elif lower.startswith("duracion:") or lower.startswith("- duracion"):
                current["duracion"] = self._extract_value(line)
            elif lower.startswith("precio:") or lower.startswith("- precio"):
                current["precio"] = self._extract_value(line)
            elif lower.startswith("url:") or lower.startswith("- url"):
                current["url"] = self._extract_value(line)

        # Add last competitor if exists
        if current.get("institucion"):
            competitors.append(Competitor(**current))

        # Fallback: extract known institutions mentioned
        if not competitors:
            for inst in known_institutions:
                if inst.lower() in text.lower():
                    competitors.append(
                        Competitor(
                            institucion=inst,
                            nombre_curso="Programa similar identificado",
                        )
                    )

        return competitors[:10]  # Limit to 10

    def _extract_topics(self, text: str) -> list[MarketTopic]:
        """Extract market topics from text.

        Args:
            text: Raw text from content analysis

        Returns:
            List of MarketTopic objects
        """
        topics = []
        lines = text.split("\n")
        current = {}

        for line in lines:
            line = line.strip()
            if not line:
                if current.get("nombre"):
                    topics.append(MarketTopic(**current))
                    current = {}
                continue

            lower = line.lower()

            if lower.startswith("tema:"):
                current["nombre"] = self._extract_value(line)
            elif lower.startswith("justificacion:"):
                current["justificacion"] = self._extract_value(line)
            elif lower.startswith("frecuencia:"):
                current["frecuencia"] = self._extract_value(line)
            elif line.startswith("- ") or line.startswith("* "):
                # Simple list item
                content = line[2:].strip()
                if ":" in content:
                    parts = content.split(":", 1)
                    topics.append(
                        MarketTopic(
                            nombre=parts[0].strip(),
                            justificacion=parts[1].strip() if len(parts) > 1 else None,
                        )
                    )
                elif len(content) > 5:
                    topics.append(MarketTopic(nombre=content))

        if current.get("nombre"):
            topics.append(MarketTopic(**current))

        return topics[:15]  # Limit to 15

    def _extract_trends(self, text: str) -> list[str]:
        """Extract trends from text.

        Args:
            text: Raw text from trends analysis

        Returns:
            List of trend strings
        """
        trends = []
        lines = text.split("\n")

        for line in lines:
            line = line.strip()

            # Look for bullet points or numbered lists
            if line.startswith("- ") or line.startswith("* "):
                trend = line[2:].strip()
                if len(trend) > 10:
                    trends.append(trend)
            elif re.match(r"^\d+\.", line):
                trend = re.sub(r"^\d+\.\s*", "", line).strip()
                if len(trend) > 10:
                    trends.append(trend)

        # Fallback: extract keywords
        if not trends:
            keywords = [
                "microlearning", "gamificacion", "AI", "machine learning",
                "hibrido", "asincrono", "cohort-based", "project-based",
                "certificacion", "networking", "mentoring",
            ]
            for kw in keywords:
                if kw.lower() in text.lower():
                    trends.append(f"Tendencia: {kw}")

        return trends[:10]  # Limit to 10

    def _extract_value(self, line: str) -> str:
        """Extract value from a 'Key: Value' formatted line.

        Args:
            line: Line to parse

        Returns:
            Extracted value
        """
        if ":" in line:
            return line.split(":", 1)[1].strip().replace("**", "")
        return line.replace("**", "").strip()
