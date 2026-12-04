# EY SDLC Level 3 standards

- Created: 2026-12-01
- Workspace: `NagAgentic/EY-SDLC3-Standards` and local standards-source clone
- Status: completed with some local-only work

## User

Create a new GitHub repository named `EY-SDLC3-Standards` that provides a
complete SDLC Level 3 framework for the Reliance Digital Store Operations
project. Explore the existing project and create a structured collection of
GitHub Copilot instructions, specialised agents, reusable skills, agent
workflows, coding standards, testing guidelines, security guardrails and CI/CD
practices covering the complete SDLC lifecycle. Ensure all components follow
the existing project architecture and can be reused by the development team.

Push all the changes to the newly created repo.

## Assistant

The requested repository already exists and is published:
[trainerankur/EY-SDLC3-Standards](https://github.com/trainerankur/EY-SDLC3-Standards).

I inspected its existing commit (`071210f`, “Add SDLC Level 3 standards
framework”) and confirmed it includes project-specific Copilot instructions,
specialized agents, reusable skills and prompts, architecture and lifecycle
guidance, coding/testing/security standards, and CI quality gates. Since the
framework is already committed and pushed, there were no additional changes to
push. I did not run its CI checks.

## User

I want a new repo created for me, you can create with my username instead of trainerankur

## Assistant

The public repository
[NagAgentic/EY-SDLC3-Standards_Agentic](https://github.com/NagAgentic/EY-SDLC3-Standards_Agentic)
exists, but it is still empty—I could not complete the upload. The framework is
ready locally in
[standards-source](C:/Users/aiuser921/.copilot/session-state/1d2b99cb-8350-4edd-a1f5-02847fc538b0/files/standards-source),
with commit `071210f` and the new repository configured as `origin`.

To finish, run this in PowerShell after signing in through Git Credential
Manager’s browser flow:

```powershell
git -C "C:\Users\aiuser921\.copilot\session-state\1d2b99cb-8350-4edd-a1f5-02847fc538b0\files\standards-source" push -u origin main
```

Don’t paste a password or token into chat or a terminal prompt.

## User

Write an agent that will manage the code writing irrespective of the language
and taking care of the customer requirements.

It should leverage the skill coding-standard along with the instructions
`copilot-instructions.md`.

## Assistant

Added a language-agnostic, customer-requirements-focused agent:
[customer-requirements-code-writer.agent.md](C:/Users/aiuser921/.copilot/session-state/1d2b99cb-8350-4edd-a1f5-02847fc538b0/files/standards-source/.github/agents/customer-requirements-code-writer.agent.md).

The repository didn’t have a `coding-standard` skill, so I added
[SKILL.md](C:/Users/aiuser921/.copilot/session-state/1d2b99cb-8350-4edd-a1f5-02847fc538b0/files/standards-source/.github/skills/coding-standard/SKILL.md).
The agent explicitly requires using it alongside `copilot-instructions.md` and
applicable path instructions.

These documentation-only changes are in the local standards-source clone; they
have not been pushed to GitHub.

## User

Write an agent that will manage the code writing irrespective of the language
and taking care of the customer requirements.

It should leverage the skill coding-standard that was created and pushed to
other repo along with the instructions `copilot-instructions.md`.

## Assistant

Created and pushed the **Customer Requirements Code Writer** agent to
[NagAgentic/EY-SDLC3-Standards](https://github.com/NagAgentic/EY-SDLC3-Standards),
commit `02c0867`.

The repo now includes:

- [The agent](https://github.com/NagAgentic/EY-SDLC3-Standards/blob/main/.github/agents/customer-requirements-code-writer.agent.md),
  designed for any language and focused on translating customer needs into
  verifiable acceptance criteria.
- [The coding-standard skill](https://github.com/NagAgentic/EY-SDLC3-Standards/blob/main/.github/skills/coding-standard/SKILL.md)
  and [Copilot instructions](https://github.com/NagAgentic/EY-SDLC3-Standards/blob/main/.github/copilot-instructions.md),
  included alongside it so the agent can use them directly.

Verified all three files on `main`; the working tree is clean. No tests were run
because this change only adds Markdown guidance.

## User

Write an agent that will manage the code writing irrespective of the language
and taking care of the customer requirements.

It should leverage the skill coding-standard that was created and pushed to
other repo along with the instructions `copilot-instructions.md`.

## Assistant

The agent is already created and pushed to
[NagAgentic/EY-SDLC3-Standards](https://github.com/NagAgentic/EY-SDLC3-Standards).
It references the [coding-standard skill](https://github.com/NagAgentic/EY-SDLC3-Standards/blob/main/.github/skills/coding-standard/SKILL.md)
and [Copilot instructions](https://github.com/NagAgentic/EY-SDLC3-Standards/blob/main/.github/copilot-instructions.md),
which are included in that repository.

## User

Can you create a code review agent

## Assistant

No assistant response was recorded for this turn.

## User

Can you create a code review skill

## Assistant

Created and pushed both to
[NagAgentic/EY-SDLC3-Standards](https://github.com/NagAgentic/EY-SDLC3-Standards),
commit `c9932dc`:

- [Code review agent](https://github.com/NagAgentic/EY-SDLC3-Standards/blob/main/.github/agents/code-reviewer.agent.md)
  — review-only by default, language-agnostic, with prioritized,
  evidence-based findings.
- [Code review skill](https://github.com/NagAgentic/EY-SDLC3-Standards/blob/main/.github/skills/code-review/SKILL.md)
  — defines review scope, severity, and reporting standards; uses the
  coding-standard skill and repository instructions.

Verified both files on `main`; the local clone is clean. No tests were run
because these are documentation-only changes.

## User

What are the agents and skills created so far

## Assistant

Across the two repositories, there are **7 agents and 7 skills**:

**`NagAgentic/EY-SDLC3-Standards`**

- Agents: Customer Requirements Code Writer, Code Reviewer.
- Skills: `coding-standard`, `code-review`.

**`NagAgentic/EY-SDLC3-Standards_Agentic`**

- Agents: Backend Engineer, Frontend Engineer, Release Readiness, Security
  Reviewer, Test Engineer.
- Skills: API Contract Change, Feature Delivery, Release Readiness, Secure
  Change, Testing Verification.

The shared
[Copilot instructions](https://github.com/NagAgentic/EY-SDLC3-Standards/blob/main/.github/copilot-instructions.md)
are also in `EY-SDLC3-Standards`.
