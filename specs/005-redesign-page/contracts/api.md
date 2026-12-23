# API Contract: Redesign Page

Base URL during local development: `http://127.0.0.1:8000`

The existing profile, file, and checklist APIs are unchanged. The redesign does not add or remove endpoints.

Checklist and file endpoints still require a saved profile. If none exists they return `403` with `{ "detail": "Save a profile with your name first" }`.

The frontend continues to use the existing requests. A failed request is shown as an error state on the page.
