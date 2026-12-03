# PROTOTERRA Documentation Index

Comprehensive documentation repository for **PROTOTERRA: Planetary Analog Finder for the Moon and Mars**, developed by **Team Endurance CXXV** for the **NASA Space Apps Challenge 2026**.

---

## Strategic & Challenge Guides

| Document | Description & Target Audience |
| :--- | :--- |
| **[`../README.md`](../README.md)** | **Main Project Overview:** Challenge summary, differentiators, supercomputing, tech stack, and installation. |
| **[`value_proposition.md`](value_proposition.md)** | **Mission Value & Pitch Deck Strategy:** Core problem, scientific differentiators, and non-substitutable planetary boundaries. |
| **[`submission.md`](submission.md)** | **NASA Space Apps Submission Audit:** Ready-to-paste text for the 7 official submission portal fields and compliance checklists. |
| **[`HISTORY.md`](HISTORY.md)** | **Phase-by-Phase Development Narrative:** Detailed engineering log from initial conception through HPC pipeline execution. |
| **[`logbook.md`](logbook.md)** | **Daily Operational Logbook:** Chronological engineering diary documenting cluster runs, decisions, and AI oversight. |

---

## Interactive Architecture Blueprints (Archify)

All six technical architecture blueprints are rendered with the **RETÍCULA Design System** and hosted live on our Firebase deployment:

| Diagram Blueprint | Live Interactive Viewer | Source Spec | Focus & Key Insights |
| :--- | :---: | :---: | :--- |
| **System Architecture** | [🏛 View Live](https://prototerra.web.app/diagrams/system-architecture.html) | [`src/system-architecture.json`](diagrams/src/system-architecture.json) | High-level component overview: HPC cluster, data store, web console, and user flows. |
| **Pipeline Lineage & Data Flow** | [🔄 View Live](https://prototerra.web.app/diagrams/pipeline-lineage.html) | [`src/pipeline-lineage.json`](diagrams/src/pipeline-lineage.json) | Complete provenance tracking from raw NASA/ESA/USGS rasters down to final JSON contract. |
| **Pipeline Execution Stages** | [⚙️ View Live](https://prototerra.web.app/diagrams/pipeline-stages.html) | [`src/pipeline-stages.json`](diagrams/src/pipeline-stages.json) | Step-by-step Slurm job execution sequence (Tasks T1 through T8) on the Yuca supercomputer. |
| **Frontend Sequence & Event Bus** | [⚡ View Live](https://prototerra.web.app/diagrams/app-sequence.html) | [`src/app-sequence.json`](diagrams/src/app-sequence.json) | Client-side reactive lifecycle: 3D orbit picking, weight adjustments, and in-memory re-ranking. |
| **Data Contract Specification** | [📋 View Live](https://prototerra.web.app/diagrams/data-contract.html) | [`src/data-contract.json`](diagrams/src/data-contract.json) | Strict JSON schema definitions for `Universe`, `Target`, `AnalogMatch`, and `MismatchVector`. |
| **Repository Layout** | [📂 View Live](https://prototerra.web.app/diagrams/repository-layout.html) | [`src/repository-layout.json`](diagrams/src/repository-layout.json) | Structural mapping of source files, configuration manifests, and test suites. |

---

## Technical Specifications & Pipeline

| Document | Purpose |
| :--- | :--- |
| **[`pipeline.md`](pipeline.md)** | **End-to-End Pipeline Manual:** Input rasters, scales, coordinate transforms (AEQD 32 km), run stages, and Yuca HPC compute allocations. |
| **[`CODEBASE_DOCUMENTATION.md`](CODEBASE_DOCUMENTATION.md)** | **Module-by-Module Technical Reference:** Detailed API documentation for Python modules in `scripts/pipeline/`. |
| **[`weights_justification.md`](weights_justification.md)** | **Mission Preset Weights Rationale:** Sensitivity analysis and physical justification for the 5 mission profiles. |

---

## Archived Pre-Code Plans & Operational Notes (`docs/archive/`)

Historical design plans, early handoffs, and brainstorming documents are preserved in `docs/archive/` for provenance:

| Document | Scope |
| :--- | :--- |
| **[`archive/implementation_plan.md`](archive/implementation_plan.md)** | Early architecture plan and data contracts. |
| **[`archive/master_plan.md`](archive/master_plan.md)** | Initial project roadmap. |
| **[`archive/plan_t4.md`](archive/plan_t4.md)** – **[`archive/plan_t7_t8.md`](archive/plan_t7_t8.md)** | Pre-code designs for Tasks T4–T8 (targets, Earth sweep, layers, match & export). |
| **[`archive/plan_t12_t15.md`](archive/plan_t12_t15.md)** – **[`archive/plan_t18_website.md`](archive/plan_t18_website.md)** | Pre-code designs for T12–T18 (ice, dust, geology, missing-data policy, plain language, website). |
| **[`archive/plan_mineralogy_context.md`](archive/plan_mineralogy_context.md)**, **[`archive/plan_mineral_dimension.md`](archive/plan_mineral_dimension.md)** | Orbital mineralogy context design (Kaguya MI, MGS TES, NASA EMIT L3). |
| **[`archive/handoff.md`](archive/handoff.md)**, **[`archive/working_without_ssh.md`](archive/working_without_ssh.md)** | Cluster continuity notes and Open OnDemand workflow. |
| **[`archive/ideas.md`](archive/ideas.md)**, **[`archive/gemini_prompt.md`](archive/gemini_prompt.md)** | Early ideation and prompt notes. |
