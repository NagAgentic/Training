# Copilot instructions

## Repository scope

- Read the relevant README and existing code/tests before making changes.
- This repository contains two separate apps: the Reliance Digital portal at the root and a standalone address book under `address-book/`. Do not assume their code, data, ports, or setup instructions are interchangeable.
- Keep changes focused on the requested app. In particular, preserve the portal when working on the address book.
- Follow existing patterns and avoid adding dependencies unless the change requires them.

## Validation

- For portal backend changes, run `python -m pytest` from `backend/`.
- For portal frontend changes, use the scripts in `frontend/package.json`; run `npm run build` to validate a production build.
- For address-book backend changes, run `python -m pytest` from `address-book/backend/`.
- For address-book frontend changes, use the scripts in `address-book/frontend/package.json`.
- Report checks that could not be run and the reason.

## App-specific requirements

- The address book is a local app that handles personal contact data. Preserve its loopback-only binding and do not expose it to a network or add external data sharing without an explicit requirement.
- Keep address-book data in its SQLite database; tests should continue using temporary databases rather than altering a developer's local contacts.
- Treat each app's README as the source of truth for its setup, ports, data behavior, and design decisions.
