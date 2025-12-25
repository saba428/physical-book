<!--
Sync Impact Report:
- Version change: N/A → 1.0.0
- Added principles: Spec-First Development, Technical Accuracy, Verifiable Content, Tight Integration, Production-Ready Code, Fully Documented Architecture
- Added sections: RAG Standards, Development Workflow
- Templates requiring updates: ✅ all updated
- Follow-up TODOs: None
-->
# AI-Spec–Driven Book with Embedded RAG Chatbot Constitution

## Core Principles

### Spec-First Development
All development begins with comprehensive specifications using Spec-Kit Plus; every feature, API, and system interaction must be defined in spec before implementation; no code changes without corresponding spec updates to ensure traceability and reproducible development.

### Technical Accuracy and Clarity
All book content and code examples must maintain the highest technical accuracy; content must be clearly written and easily understandable; documentation must be comprehensive and free from ambiguity to ensure user success.

### Verifiable, Non-Hallucinated Content
All content must be fact-based and verifiable; no hallucinated information or unverified claims; RAG chatbot responses must be grounded strictly in retrieved content and never generate information beyond the source material.

### Tight Integration between Docs and AI
The book content and RAG chatbot must be tightly integrated; the AI must respond directly to book content with precise context; selected-text mode must limit context precisely to user-selected content only.

### Production-Ready, Modular Code
All code must be production-ready quality with modular, reusable components; code must follow clean architecture principles; no technical debt or shortcuts that compromise maintainability and scalability.

### Fully Documented Architecture and Setup
Every component, API, and system must be fully documented; setup procedures must be clear and reproducible; no undocumented or proprietary APIs; all dependencies and their purposes must be explicitly documented.

## RAG Standards

Stack: OpenAI Agents/ChatKit, FastAPI, Neon Serverless Postgres, Qdrant Cloud; Answers must be grounded strictly in retrieved content; Selected-text mode must limit context precisely; All RAG components must be modular and testable; Performance and reliability metrics must be established and monitored.

## Development Workflow

Use Spec-Kit Plus and Claude Code for all development; Create Docusaurus site deployed on GitHub Pages; Implement embedded RAG chatbot that answers questions about book content; Follow spec-driven development with traceability from requirements to implementation; All changes must pass through comprehensive testing and validation.

## Governance

This constitution governs all development activities for the AI-Spec–Driven Book project; All PRs and reviews must verify compliance with these principles; Amendments require documentation of rationale and approval from project stakeholders; Version control must track all changes with clear justification; Code quality, testing, and security standards must be maintained throughout development.

**Version**: 1.0.0 | **Ratified**: 2025-12-24 | **Last Amended**: 2025-12-24