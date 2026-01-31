"""Course generation API endpoints."""

from fastapi import APIRouter, HTTPException

from app.models import (
    Curriculum,
    Workshop,
    GenerateCurriculumRequest,
    EditWorkshopRequest,
    ValidationResult,
)
from app.services.course_service import get_course_service

router = APIRouter(prefix="/api/courses", tags=["courses"])


@router.post("/generate", response_model=Curriculum)
async def generate_curriculum(request: GenerateCurriculumRequest) -> Curriculum:
    """Generate a complete curriculum.

    Creates a full course structure with workshops following IMB style rules.

    Args:
        request: Course input and optional research context

    Returns:
        Generated Curriculum
    """
    service = get_course_service()

    try:
        return await service.generate(
            course_input=request.course_input,
            research=request.research,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/workshops/{idx}/edit", response_model=Workshop)
async def edit_workshop(idx: int, request: EditWorkshopRequest) -> Workshop:
    """Edit a workshop based on feedback.

    Modifies the workshop according to user feedback while
    maintaining IMB style rules.

    Args:
        idx: Workshop index (0-based)
        request: Workshop data and feedback

    Returns:
        Edited Workshop
    """
    service = get_course_service()

    try:
        return await service.edit_workshop(
            workshop=request.workshop,
            feedback=request.feedback,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate", response_model=ValidationResult)
async def validate_curriculum(curriculum: Curriculum) -> ValidationResult:
    """Validate a curriculum against IMB rules.

    Checks for:
    - Prohibited words in workshop names
    - Correct Bloom's taxonomy verbs in objectives
    - Exactly 5 topics per workshop
    - Complete practical activities

    Args:
        curriculum: Curriculum to validate

    Returns:
        ValidationResult with errors and warnings
    """
    service = get_course_service()
    return service.validate_curriculum(curriculum)


@router.post("/workshops/validate", response_model=ValidationResult)
async def validate_workshop(workshop: Workshop) -> ValidationResult:
    """Validate a single workshop.

    Args:
        workshop: Workshop to validate

    Returns:
        ValidationResult with errors and warnings
    """
    service = get_course_service()
    return service.validate_workshop(workshop)
