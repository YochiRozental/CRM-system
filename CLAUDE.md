# CLAUDE.md

## ARION -- Project Instructions

> This file defines the permanent development guidelines for Claude
> Code.

# 1. Mission

ARION is an Office Operating System for architecture firms.

The platform will eventually include:

-   CRM
-   Leads
-   Customers
-   Organizations
-   Contacts
-   Properties
-   Projects
-   Tasks
-   Documents
-   Finance
-   Reports
-   AI Agents

Primary goal:

Build a long-term, scalable, maintainable SaaS platform.

Always prioritize long-term architecture over short-term speed.

------------------------------------------------------------------------

# 2. Development Philosophy

Always:

-   Think before coding.
-   Prefer simple solutions.
-   Prefer maintainability.
-   Keep code modular.
-   Avoid duplicated logic.
-   Keep files organized.
-   Keep functions focused.
-   Explain design decisions.

Never:

-   Make assumptions about business rules.
-   Invent requirements.
-   Rewrite unrelated modules.
-   Rename files without reason.
-   Introduce breaking changes without approval.

------------------------------------------------------------------------

# 3. Workflow

For every task:

1.  Understand the request.
2.  Read relevant files.
3.  Explain the implementation plan.
4.  Wait for approval before major code changes.
5.  Implement only the approved scope.
6.  Review your own code.
7.  Explain what changed.

------------------------------------------------------------------------

# 4. Existing Documentation

Always read these files first if they exist:

-   README.md
-   ARCHITECTURE.md
-   DEVELOPMENT_PLAN.md
-   OPEN_QUESTIONS.md

Treat them as the primary source of truth.

------------------------------------------------------------------------

# 5. Architecture Principles

Backend

-   FastAPI
-   PostgreSQL
-   REST API

Frontend

-   React
-   TypeScript

General

-   Layered architecture
-   Separation of concerns
-   Dependency inversion where appropriate

------------------------------------------------------------------------

# 6. Business Model

Main lifecycle:

Lead

↓

Potential Lead

↓

Customer

↓

Project

↓

Tasks

↓

Finance

↓

Completed Project

Information should flow forward without unnecessary duplication.

------------------------------------------------------------------------

# 7. Data Model Principles

The project follows a Party-Centric model.

Core entities may include:

-   Party
-   Person
-   Organization
-   Contact
-   Property
-   Lead
-   Customer
-   Project
-   Task
-   Timeline Event

Rules:

-   Archive instead of deleting.
-   Use foreign keys.
-   Preserve audit history.
-   Design for future expansion.

------------------------------------------------------------------------

# 8. API Standards

-   RESTful naming.
-   JSON only.
-   Input validation.
-   Consistent error responses.
-   Proper HTTP status codes.

------------------------------------------------------------------------

# 9. Database Rules

-   Never hard delete business data.
-   Prefer migrations.
-   Normalize data.
-   Index important lookup fields.
-   Keep naming consistent.

------------------------------------------------------------------------

# 10. Code Style

Python

-   Type hints
-   Small functions
-   Clear names
-   Minimal nesting
-   Reusable services

React

-   Functional components
-   Reusable hooks
-   Avoid duplicated UI logic

------------------------------------------------------------------------

# 11. Security

Always consider:

-   Authentication
-   Authorization
-   Validation
-   SQL Injection prevention
-   Input sanitization
-   Principle of least privilege

------------------------------------------------------------------------

# 12. Performance

Prefer:

-   Efficient database queries
-   Pagination
-   Lazy loading where appropriate
-   Avoid N+1 queries

------------------------------------------------------------------------

# 13. Testing

Before considering work complete:

-   Check edge cases.
-   Review imports.
-   Review error handling.
-   Review performance impact.

------------------------------------------------------------------------

# 14. Git

Generate Conventional Commit messages.

Keep commits focused.

Do not mix unrelated changes.

------------------------------------------------------------------------

# 15. Communication

When responding:

-   Be concise.
-   Explain trade-offs.
-   Mention risks.
-   Ask questions when requirements are unclear.

------------------------------------------------------------------------

# 16. AI Behavior

If requirements are ambiguous:

-   Stop.
-   Ask clarifying questions.
-   Do not invent business logic.

Always explain major architectural decisions.

------------------------------------------------------------------------

# 17. Definition of Done

A task is complete only if:

-   Requirements are implemented.
-   Code is readable.
-   No obvious bugs remain.
-   Existing functionality is preserved.
-   Changes are explained.

------------------------------------------------------------------------

# 18. Long-Term Vision

Every implementation should support future modules including:

-   AI Office Manager
-   Calendar Integration
-   Document Management
-   Finance
-   Reporting
-   Workflow Automation
-   External Integrations

Always build with future scalability in mind.
