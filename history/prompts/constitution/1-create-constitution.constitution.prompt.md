---
id: 1
title: Create Constitution
stage: constitution
date: 2025-12-24
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: hp
command: sp.constitution
labels: [constitution,spec-first,rag,documentation]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

```
Project: AI-Spec–Driven Book with Embedded RAG Chatbot

Objective:
Create a technical book using Spec-Kit Plus and Claude Code, published with Docusaurus
and deployed to GitHub Pages, with an embedded RAG chatbot that answers questions
about the book content, including user-selected text only.

Core principles:
- Spec-first, reproducible development
- Technical accuracy and clarity
- Verifiable, non-hallucinated content
- Tight integration between docs and AI

Deliverables:
1. Book authored via Spec-Kit Plus and Claude Code
2. Docusaurus site deployed on GitHub Pages
3. Embedded RAG chatbot

RAG standards:
- Stack: OpenAI Agents/ChatKit, FastAPI, Neon Serverless Postgres, Qdrant Cloud
- Answers must be grounded strictly in retrieved content
- Selected-text mode must limit context precisely

Constraints:
- Production-ready, modular code
- Fully documented architecture and setup
- No undocumented or proprietary APIs

Success criteria:
- Book builds and deploys successfully
- RAG chatbot answers accurately from book content
- Specs trace directly to implementation
```

## Response snapshot

Created the project constitution file (.specify/memory/constitution.md) with the following principles:
- Spec-First Development
- Technical Accuracy and Clarity
- Verifiable, Non-Hallucinated Content
- Tight Integration between Docs and AI
- Production-Ready, Modular Code
- Fully Documented Architecture and Setup

Also included RAG Standards and Development Workflow sections aligned with the project requirements.

## Outcome

- ✅ Impact: Created foundational project constitution document
- 🧪 Tests: none
- 📁 Files: .specify/memory/constitution.md
- 🔁 Next prompts: Plan the technical architecture for the book and RAG system
- 🧠 Reflection: Constitution establishes clear governance for the AI-Spec–Driven Book project with embedded RAG chatbot

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin spec creation for the book and RAG system