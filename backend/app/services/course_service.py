"""Course service for curriculum generation."""

from typing import Optional

from app.models import (
    Curriculum,
    CourseInput,
    Workshop,
    ResearchResult,
    ValidationResult,
)
from app.core import CurriculumValidator
from app.crew import CourseCrew


class CourseService:
    """Service for generating and managing courses."""

    def __init__(self):
        """Initialize course service."""
        self.crew = CourseCrew()
        self.validator = CurriculumValidator()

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
        # Validate input first
        input_validation = self.validator.validate_course_input(course_input)
        if not input_validation.valid:
            error_msgs = [e.message for e in input_validation.errors]
            raise ValueError(f"Invalid input: {'; '.join(error_msgs)}")

        # Generate curriculum
        curriculum = await self.crew.generate(course_input, research)

        return curriculum

    async def edit_workshop(
        self,
        workshop: Workshop,
        feedback: str,
    ) -> Workshop:
        """Edit a workshop based on feedback.

        Args:
            workshop: Workshop to edit
            feedback: User feedback for modifications

        Returns:
            Edited Workshop
        """
        return await self.crew.edit_workshop(workshop, feedback)

    def validate_curriculum(self, curriculum: Curriculum) -> ValidationResult:
        """Validate a curriculum against IMB rules.

        Args:
            curriculum: Curriculum to validate

        Returns:
            ValidationResult with errors and warnings
        """
        return self.validator.validate_curriculum(curriculum)

    def validate_workshop(self, workshop: Workshop) -> ValidationResult:
        """Validate a single workshop.

        Args:
            workshop: Workshop to validate

        Returns:
            ValidationResult with errors and warnings
        """
        return self.validator.validate_workshop(workshop)

    def validate_input(self, course_input: CourseInput) -> ValidationResult:
        """Validate course input before generation.

        Args:
            course_input: Course input to validate

        Returns:
            ValidationResult
        """
        return self.validator.validate_course_input(course_input)


# Singleton instance
_course_service: Optional[CourseService] = None


def get_course_service() -> CourseService:
    """Get course service singleton."""
    global _course_service
    if _course_service is None:
        _course_service = CourseService()
    return _course_service
