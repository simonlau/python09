# Pydantic Models and Validation

> Sources: Cosmic Data Observatory course document, Unknown; Harrison Hoffman (Real Python), 2024-04-10
> Raw: [cosmic-data-pydantic-models-validation](../../raw/pydantic/cosmic-data-pydantic-models-validation.md); [2024-04-10-pydantic-simplifying-data-validation](../../raw/pydantic/2024-04-10-pydantic-simplifying-data-validation.md)
> Updated: 2026-12-09

## Overview

Pydantic is Python's most widely used data validation library. You declare data shapes as typed models and Pydantic parses, validates, coerces, and serializes incoming data. Its distinguishing features are customization (nearly any Python object can be validated), flexibility (lax coercion or strict enforcement), serialization to dictionaries and JSON, performance from a Rust-based core, and deep ecosystem adoption: FastAPI, LangChain, and Polars depend on it. The Cosmic Data Observatory activity teaches it through space-themed exercises that progress from simple models to custom business rules and nested structures, targeting Pydantic 2.x on Python 3.10 or later.

## Core Building Blocks

### BaseModel

`BaseModel` is the foundation of every Pydantic model. Inheriting from it turns a class of annotated attributes into a validated data class, comparable to a dataclass but focused on automatic parsing, validation, and serialization.

### Field

`Field(...)` attaches validation constraints, descriptions, and defaults to individual attributes. Commonly used parameters:

- `default_factory`: a callable that generates the default value (for example `uuid4` for IDs)
- `frozen`: makes a field immutable after instantiation
- `min_length` / `max_length`: bounds for strings
- `pattern`: a regex the string must match
- `alias`: an alternative input name used when validating or serializing
- `gt` / `lt`: numeric bounds (greater than / less than)
- `repr`: whether the field appears in the model's representation

### Validators

Two decorator types cover custom logic:

- `@field_validator("field_name")` applies to one field and must be defined as a class method.
- `@model_validator(mode='after')` runs on the whole model after field validation; it receives the instance and must return `self` (annotated as `Self`).

`@model_validator` replaces Pydantic v1's `@validator`, which is deprecated in v2.

## Model Lifecycle: Validation and Serialization

`BaseModel` ships with methods for moving between Python objects, dictionaries, and JSON:

| Method | Direction | Purpose |
|--------|-----------|---------|
| `.model_validate(dict)` | in | Validate a dictionary into a model |
| `.model_validate_json(str)` | in | Validate a JSON string into a model |
| `.model_dump()` | out | Serialize to a dictionary |
| `.model_dump_json()` | out | Serialize to a JSON string |
| `.model_json_schema()` | out | Produce a JSON schema describing the model |

The JSON schema is what makes Pydantic models self-documenting: other languages and tools can validate the serialized JSON without knowing the Python class.

## Validation Patterns

### Enums for closed sets

Enums constrain a field to a fixed vocabulary: contact types (`radio`, `visual`, `physical`, `telepathic`), crew ranks (`cadet`, `officer`, `lieutenant`, `captain`, `commander`), or departments (`HR`, `SALES`, `IT`, `ENGINEERING`).

### Nested models

A model can contain other models. A `SpaceMission` holds a crew list of 1-12 `CrewMember` objects, each with its own validated fields (member ID, name, rank, age 18-80, specialization, years of experience 0-50, active flag). When a nested member fails validation, the error is reported in the context of the parent model.

### Custom business rules

`model_validator(mode='after')` expresses cross-field rules that field constraints cannot capture:

- Identifier prefixes: contact IDs must start with "AC", mission IDs with "M".
- Conditional requirements: physical contact reports must be verified; telepathic contact requires at least 3 witnesses; strong signals (> 7.0) should include a received message.
- Mission safety: at least one Commander or Captain, all crew active, and missions longer than 365 days need 50% experienced crew (5+ years).

## Validating Function Arguments

The `@validate_call` decorator extends Pydantic's validation to ordinary function arguments, without a `BaseModel`:

```python
from typing import Annotated
from pydantic import Field, EmailStr, PositiveFloat, validate_call


@validate_call
def send_invoice(
    client_name: Annotated[str, Field(min_length=1)],
    client_email: EmailStr,
    items_purchased: list[str],
    amount_owed: PositiveFloat,
) -> str: ...
```

Use `Annotated` when a function argument needs `Field` metadata. Invalid calls raise the same detailed `ValidationError` you get from models, listing each offending argument.

## Settings Management

`pydantic-settings` (a separate pip package) handles configuration from environment variables. Its `BaseSettings` class works like `BaseModel`, except missing fields are read from the environment, matched case-insensitively by default. `SettingsConfigDict` customizes that behavior (env file, encoding, case sensitivity, extra-variable policy). See [Pydantic Settings Management](pydantic-settings-management.md).

## The Exercise Progression

| Exercise | Model | Focus |
|----------|-------|-------|
| 0 | `SpaceStation` | Basic `BaseModel` creation and `Field` constraints |
| 1 | `AlienContact` | Custom validation via `@model_validator` for business rules |
| 2 | `SpaceMission` / `CrewMember` | Nested models and complex relationships |

## Practical Notes

- Pydantic automatically converts compatible types, such as a date string into a `date` or a string into a `Department` enum member.
- Validation errors are detailed and aggregated per field: an out-of-range crew size yields "Input should be less than or equal to 20".
- The activity requires flake8 compliance, comprehensive type annotations checked with mypy, exception handling, a virtual environment, and pip as the package manager.

## See Also

- [Pydantic Settings Management](pydantic-settings-management.md)
