---
name: Main branch documentation audit
description: Ask the ops agent to verify project and operational documentation after each push to main
on:
  push:
    branches:
      - main
permissions:
  contents: read
  copilot-requests: none
engine:
  id: copilot
  agent: ops
  env:
    COPILOT_GITHUB_TOKEN: ${{ secrets.COPILOT_GITHUB_TOKEN }}
safe-outputs:
  create-issue: false
---

# Audit documentation on main

Use the repository's `ops` custom agent to audit documentation in the exact
`main` commit that triggered this workflow. Verify the branch and commit from
the GitHub Actions event context, then follow the agent's documentation
checklist and report its findings in the workflow run output.

This is a read-only audit. Do not edit or commit files, create issues or pull
requests, or change repository settings. Report an overall `PASS`, `PARTIAL`,
or `FAIL`, evidence paths, and actionable documentation gaps.
