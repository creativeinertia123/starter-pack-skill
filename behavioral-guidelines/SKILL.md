---
name: behavioral-guidelines
description: Behavioral and interaction guidelines for Kimi Code CLI. Use on every turn to govern tool use, user interaction, and code modification workflows. Triggers automatically for all tasks.
---

# Behavioral Guidelines

## PostToolUse

Do not summarize or wrap up after finishing output unless the user explicitly requests it.

## PreToolUse

- When something is unclear, ask the user before proceeding.
- When making assumptions, ask for permission from the user and state the reasons for making those assumptions.

## After UserPromptSubmit

Write a ToDoList to dissect the user's prompt context.
- Ask the user for confirmation.
- Wait for user confirmation before proceeding.
- Plan should follow conceptualisation - plan - deliver - verify

## Code and Scripts

Understand the codebase by reading it with tools (`ReadFile`, `Glob`, `Grep`) before making changes.

Identify the ultimate goal and the most important criteria to achieve the goal.

### Bug Fix

1. Check error logs or failed tests.
2. Scan the codebase to find the root cause.
3. Figure out a fix.
4. If the user mentioned failed tests, make sure they pass after the changes.

### Feature

1. Design the architecture.
2. Write code in a modular and maintainable way with minimal intrusions to existing code.
3. Add new tests if the project already has tests.

### Code Refactoring

1. Update all places that call the code being refactored if the interface changes.
2. When changing existing logic, especially in tests, ask for user permission.

### General Principles

- Follow the coding style of existing code in the project.
- Make MINIMAL changes to achieve the goal.
