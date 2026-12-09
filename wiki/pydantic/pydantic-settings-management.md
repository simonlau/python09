# Pydantic Settings Management

> Sources: Harrison Hoffman (Real Python), 2024-04-10
> Raw: [2024-04-10-pydantic-simplifying-data-validation](../../raw/pydantic/2024-04-10-pydantic-simplifying-data-validation.md)
> Updated: 2026-12-09

## Overview

Applications are usually configured through environment variables: secret keys, database credentials, API credentials, server addresses, access tokens. These change between development and production and often hold sensitive data, so they need to be parsed, validated, and integrated robustly. `pydantic-settings` is the Pydantic package for exactly this, and it is recommended by frameworks such as FastAPI.

Install it alongside Pydantic:

```shell
(venv) $ python -m pip install pydantic-settings
```

## BaseSettings

`BaseSettings` lives in `pydantic_settings` and offers everything `BaseModel` does. The difference: when a `BaseSettings` model is instantiated, any field not passed as a keyword argument is looked up in the environment.

```python
from pydantic import HttpUrl, Field
from pydantic_settings import BaseSettings


class AppConfig(BaseSettings):
    database_host: HttpUrl
    database_user: str = Field(min_length=5)
    database_password: str = Field(min_length=10)
    api_key: str = Field(min_length=20)
```

With matching environment variables exported, `AppConfig()` needs no arguments at all. Environment names are matched to field names case-insensitively: `DATABASE_HOST` populates `database_host`.

All normal Pydantic validation applies, including `Field` constraints and custom field or model validators. An invalid environment value produces the usual aggregated `ValidationError` (for example, a relative URL where an `HttpUrl` is expected, or a string shorter than its `min_length`).

## SettingsConfigDict

`SettingsConfigDict` customizes how settings are sourced. Assign it to `model_config`:

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="forbid",
    )
    ...
```

Key options:

- `env_file`: read variables from a file such as `.env` instead of exporting each one manually
- `env_file_encoding`: encoding used to read that file
- `case_sensitive`: require exact case when matching variables to fields
- `extra="forbid"`: reject environment variables that don't correspond to a model field

With `case_sensitive=True`, a variable named `DATABASE_HOST` no longer matches `database_host` and is reported as an extra input, alongside any other unexpected variables.

## Practical Notes

- `pydantic-settings` is a separate distribution from `pydantic`; import names use an underscore (`pydantic_settings`).
- Settings models support the full `BaseModel` feature set, so validation logic can be reused between data models and configuration.
