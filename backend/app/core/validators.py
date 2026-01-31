"""Curriculum validation rules matching IMB style guide."""

from typing import Optional
from app.models import (
    Curriculum,
    Workshop,
    CourseInput,
    ValidationResult,
    ValidationError,
)


# Prohibited words in workshop names
PROHIBITED_NAMING_WORDS = [
    "introduccion",
    "fundamentos",
    "basico",
    "basica",
    "teoria",
    "teorico",
    "generalidades",
    "conceptos",
    "principios",
    "nociones",
]

# Prohibited verbs in objectives (lower-order Bloom's)
PROHIBITED_OBJECTIVE_VERBS = [
    "conocer",
    "entender",
    "aprender",
    "comprender",
    "saber",
]

# Recommended verbs (higher-order Bloom's)
RECOMMENDED_VERBS = [
    "disenar",
    "implementar",
    "optimizar",
    "automatizar",
    "estructurar",
    "auditar",
    "evaluar",
    "liderar",
    "desarrollar",
    "construir",
    "planificar",
    "analizar",
    "comparar",
    "ejecutar",
    "aplicar",
]


class CurriculumValidator:
    """Validator for curriculum following IMB style rules."""

    def validate_course_input(self, input: CourseInput) -> ValidationResult:
        """Validate course input before generation.

        Args:
            input: Course input data

        Returns:
            ValidationResult with errors and warnings
        """
        errors = []
        warnings = []

        # Validate course code
        if not input.codigo_curso or len(input.codigo_curso.strip()) < 2:
            errors.append(
                ValidationError(
                    field="codigo_curso",
                    message="El codigo es requerido (minimo 2 caracteres)",
                )
            )

        # Validate course name
        if not input.nombre_curso or len(input.nombre_curso.strip()) < 5:
            errors.append(
                ValidationError(
                    field="nombre_curso",
                    message="El nombre es requerido (minimo 5 caracteres)",
                )
            )

        # Validate workshop count
        if input.cantidad_talleres < 1:
            errors.append(
                ValidationError(
                    field="cantidad_talleres",
                    message="Debe haber al menos 1 taller",
                )
            )
        elif input.cantidad_talleres > 12:
            errors.append(
                ValidationError(
                    field="cantidad_talleres",
                    message="No se pueden generar mas de 12 talleres",
                )
            )

        # Validate tentative topics
        if not input.temas_tentativos or len(input.temas_tentativos.strip()) < 10:
            errors.append(
                ValidationError(
                    field="temas_tentativos",
                    message="Los temas tentativos son requeridos (minimo 10 caracteres)",
                )
            )

        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
        )

    def validate_curriculum(self, curriculum: Curriculum) -> ValidationResult:
        """Validate a generated curriculum.

        Args:
            curriculum: The curriculum to validate

        Returns:
            ValidationResult with errors and warnings
        """
        errors = []
        warnings = []

        if not curriculum.talleres:
            errors.append(
                ValidationError(
                    field="talleres",
                    message="El curriculum debe tener al menos un taller",
                )
            )
            return ValidationResult(valid=False, errors=errors)

        for i, taller in enumerate(curriculum.talleres):
            workshop_errors, workshop_warnings = self._validate_workshop(taller, i)
            errors.extend(workshop_errors)
            warnings.extend(workshop_warnings)

        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
        )

    def validate_workshop(self, workshop: Workshop) -> ValidationResult:
        """Validate a single workshop.

        Args:
            workshop: The workshop to validate

        Returns:
            ValidationResult with errors and warnings
        """
        errors, warnings = self._validate_workshop(workshop, workshop.numero_taller - 1)
        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
        )

    def _validate_workshop(
        self, workshop: Workshop, index: int
    ) -> tuple[list[ValidationError], list[ValidationError]]:
        """Internal workshop validation.

        Args:
            workshop: Workshop to validate
            index: Workshop index for error messages

        Returns:
            Tuple of (errors, warnings)
        """
        errors = []
        warnings = []
        prefix = f"Taller {index + 1}"

        # Validate workshop name
        if not workshop.nombre_taller:
            errors.append(
                ValidationError(
                    field=f"talleres[{index}].nombre_taller",
                    message=f"{prefix}: Falta nombre_taller",
                )
            )
        else:
            name_lower = self._normalize(workshop.nombre_taller)
            for word in PROHIBITED_NAMING_WORDS:
                if word in name_lower:
                    errors.append(
                        ValidationError(
                            field=f"talleres[{index}].nombre_taller",
                            message=f'{prefix}: El nombre no debe contener "{word}"',
                        )
                    )

        # Validate objective
        if not workshop.objetivo_general:
            errors.append(
                ValidationError(
                    field=f"talleres[{index}].objetivo_general",
                    message=f"{prefix}: Falta objetivo_general",
                )
            )
        else:
            obj_lower = self._normalize(workshop.objetivo_general)

            # Check for prohibited verbs
            for verb in PROHIBITED_OBJECTIVE_VERBS:
                if obj_lower.startswith(verb) or f" {verb}" in obj_lower:
                    warnings.append(
                        ValidationError(
                            field=f"talleres[{index}].objetivo_general",
                            message=f'{prefix}: Evitar verbo "{verb}" en objetivo',
                            severity="warning",
                        )
                    )

            # Check for recommended verbs
            has_recommended = any(
                obj_lower.startswith(v) or f" {v}" in obj_lower
                for v in RECOMMENDED_VERBS
            )
            if not has_recommended:
                warnings.append(
                    ValidationError(
                        field=f"talleres[{index}].objetivo_general",
                        message=f"{prefix}: Considerar usar verbos de Bloom de orden superior",
                        severity="warning",
                    )
                )

        # Validate topics count
        if not workshop.temas:
            errors.append(
                ValidationError(
                    field=f"talleres[{index}].temas",
                    message=f"{prefix}: Falta array de temas",
                )
            )
        elif len(workshop.temas) != 5:
            errors.append(
                ValidationError(
                    field=f"talleres[{index}].temas",
                    message=f"{prefix}: Debe tener exactamente 5 temas (tiene {len(workshop.temas)})",
                )
            )

        # Validate practical activity
        if not workshop.actividad_practica:
            errors.append(
                ValidationError(
                    field=f"talleres[{index}].actividad_practica",
                    message=f"{prefix}: Falta actividad_practica",
                )
            )
        else:
            activity = workshop.actividad_practica

            if not activity.herramienta_principal:
                warnings.append(
                    ValidationError(
                        field=f"talleres[{index}].actividad_practica.herramienta_principal",
                        message=f"{prefix}: La actividad debe especificar una herramienta",
                        severity="warning",
                    )
                )

            if len(activity.objetivos) < 3:
                warnings.append(
                    ValidationError(
                        field=f"talleres[{index}].actividad_practica.objetivos",
                        message=f"{prefix}: La actividad debe tener al menos 3 objetivos",
                        severity="warning",
                    )
                )

            if len(activity.entregables) < 1:
                errors.append(
                    ValidationError(
                        field=f"talleres[{index}].actividad_practica.entregables",
                        message=f"{prefix}: La actividad debe tener al menos 1 entregable",
                    )
                )

        return errors, warnings

    def _normalize(self, text: str) -> str:
        """Normalize text for comparison (lowercase, no accents).

        Args:
            text: Text to normalize

        Returns:
            Normalized text
        """
        import unicodedata

        # Lowercase
        text = text.lower()
        # Remove accents
        text = unicodedata.normalize("NFKD", text)
        text = "".join(c for c in text if not unicodedata.combining(c))
        return text
