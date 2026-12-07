# Pydantic Models and Validation

> Sources: Cosmic Data Observatory course document, Unknown
> Raw: [cosmic-data-pydantic-models-validation](../../raw/pydantic/cosmic-data-pydantic-models-validation.md)
> Updated: 2026-12-06

## Overview

Pydantic is Python's data validation library: you declare data shapes as typed models and Pydantic validates, coerces, and normalizes incoming data. The Cosmic Data Observatory activity teaches it through space-themed exercises that progress from simple models to custom business rules and nested structures. It targets Pydantic 2.x on Python 3.10 or later.

## Core Building Blocks

### BaseModel

`BaseModel` is the foundation of every Pydantic model. Inheriting from it turns a class of annotated attributes into a validated data class.

### Field

`Field(...)` attaches validation constraints, descriptions, and defaults to individual attributes. Typical uses:

- String length bounds (e.g., a station ID of 3-10 characters, a name of 1-50)
- Numeric ranges (e.g., power and oxygen levels between 0.0 and 100.0)
- Defaults (e.g., `is_operational` defaults to `True`, `is_verified` to `False`)
- Optional fields with a maximum length (e.g., notes capped at 200 characters)

### model_validator

`@model_validator(mode='after')` runs custom logic after all field-level validation has passed. It replaces Pydantic v1's `@validator`, which is deprecated in v2. The validator receives the model instance and must return `self`.

## Validation Patterns

### Enums for closed sets

Enums constrain a field to a fixed vocabulary: contact types (`radio`, `visual`, `physical`, `telepathic`) and crew ranks (`cadet`, `officer`, `lieutenant`, `captain`, `commander`).

### Nested models

A model can contain other models. A `SpaceMission` holds a crew list of 1-12 `CrewMember` objects, each with its own validated fields (member ID, name, rank, age 18-80, specialization, years of experience 0-50, active flag). When a nested member fails validation, the error is reported in the context of the parent model.

### Custom business rules

`model_validator(mode='after')` expresses cross-field rules that field constraints cannot capture:

- Identifier prefixes: contact IDs must start with "AC", mission IDs with "M".
- Conditional requirements: physical contact reports must be verified; telepathic contact requires at least 3 witnesses; strong signals (> 7.0) should include a received message.
- Mission safety: at least one Commander or Captain, all crew active, and missions longer than 365 days need 50% experienced crew (5+ years).

## The Exercise Progression

| Exercise | Model | Focus |
|----------|-------|-------|
| 0 | `SpaceStation` | Basic `BaseModel` creation and `Field` constraints |
| 1 | `AlienContact` | Custom validation via `@model_validator` for business rules |
| 2 | `SpaceMission` / `CrewMember` | Nested models and complex relationships |

## Practical Notes

- Pydantic automatically converts compatible types, such as a string timestamp into a `datetime`.
- Validation errors are detailed: an out-of-range crew size yields "Input should be less than or equal to 20".
- The activity requires flake8 compliance, comprehensive type annotations checked with mypy, exception handling, a virtual environment, and pip as the package manager.
