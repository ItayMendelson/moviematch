# Final Project Guidelines

Spec-Driven Development in the AI Era | Academic Semester October 2026

Team project • Kiro IDE • AI-assisted software development

## Purpose and philosophy

Develop a meaningful software product or service using Spec-Driven Development (SDD) with Kiro IDE. Your primary responsibility is not to type every line of code yourself; it is to define the problem precisely, direct AI-assisted work through high-quality context and specifications, make and justify technical decisions, and independently verify the result.

The project is evaluated on both the delivered system and the quality of the engineering process. More code, more prompts, more diagrams, or more tools do not automatically earn a higher grade. Relevance, clarity, correctness, traceability, maintainability, and evidence of professional judgment do.

According to the course syllabus, the final project contributes 80% of the overall course grade. The rubric below determines the project grade (out of 100); the remaining 20% of the course grade is determined separately under the syllabus.

## Project expectations

- Choose a realistic problem with clearly defined users, business value, boundaries, and a demonstrable end-to-end workflow. The chosen scope must be achievable by the deadline for submitting the final project on January 11, 2027.

- Use Kiro IDE and keep steering documents distinct from feature-specific specifications. Each implemented feature should be driven by explicit requirements, design, and executable tasks.

- Use AI substantially, but inspect its proposals and generated artifacts. You are accountable for architecture, implementation quality, tests, security, licensing, and factual claims.

- Integrate at least one purposeful MCP server and at least one purposeful Skill. Existing components are acceptable when appropriate; develop your own when that is necessary to meet a genuine project need. Be ready to demonstrate both.

- Apply useful diagrams (such as UML Use Case, Deployment, Class, Sequence, State, Activity, Package and Component), automated verification, and use Kiro hooks or equivalent workflow automation where beneficial.

- Keep project materials and reproducible execution instructions secured with a backup.

## 3. Milestones and required submissions

| Due date | Milestone | Required deliverable |
| --- | --- | --- |
| 30 Nov 2026 | Team | Team-member names |
| 6 Dec 2026 | Proposal | Concise description including problem, users, expected value, proposed scope. |
| 7 Dec 2026 | Steering documents | Initial Kiro steering documents: project-wide conventions, domain context, business/legal constraints, technical principles and relevant diagrams. The steering documents should include (at a minimum) at least a single UML Use Case diagram and a single UML Deployment Diagram. |
| 14 Dec 2026 | Requirements | Requirements for the agreed scope, using EARS where suitable; acceptance criteria, key nonfunctional requirements |
| 21 Dec 2026 | Design | Architecture and detailed design, interfaces, data model, diagrams, risks, alternatives and design decisions; preliminary task plan. |
| 28 Dec 2026 | Skill | A custom Skill with its instructions and supporting assets, evidence of use, and rationale. |
| 4 Jan 2027 | Beta version | Runnable end-to-end beta, current specs/tasks, basic automated tests, setup instructions, known issues and remaining-work list. |
| 11 Jan 2027 | Final submission (Monday) | A ZIP file of the project folder and a PDF file (slides). The slides include the six slides listed in section 5. The submitted slides must not include the team members' names or the name of the university; the first page shows only the team name and the project name. |
| 12 Jan 2027 | Presenting in class | Add the team members' names and the university name to the slides, and provide a link that everyone can use to try the project. |

All milestones are mandatory. Submit through the course-designated channel (Moodle) by the specific time announced for that milestone.

Late-submission penalty: Every delay of 1 hour in submitting any project milestone will lead to a deduction of 2% of the project grade. The deduction applies to each late milestone and accumulates across milestones; any applicable exception must be explicitly approved under course procedures. You can at any time make a decision to introduce any change to any of the material that you have already submitted (till January 11, 2027).

## 4. Evaluation rubric — 100 points

Each category is worth 10 points. The assessment considers relevance and correctness of decisions, not simply the presence of artifacts.

| Criterion | Weight | What is evaluated |
| --- | --- | --- |
| Working software | 10% | End-to-end functionality, meaningful scope, reliability, and reproducibility. |
| Presentation and defense | 10% | Clear slides, live demonstration, convincing explanations, shared team understanding. |
| Steering documents | 10% | Persistent context, conventions, business/legal constraints, and effective diagrams. |
| Requirements | 10% | Clarity, EARS usage, completeness, measurability and acceptance criteria. |
| Design | 10% | Architecture, interfaces, data, trade-offs, risks and alignment to requirements. |
| MCP server integration | 10% | Purposeful MCP usage, configuration, safe operation and demonstration. |
| Skills | 10% | Well-designed Skill, reuse, applicability, verification and demonstration. |
| Task planning and traceability | 10% | Decomposition, dependencies, waves, and traceability. |
| Testing and quality assurance | 10% | Automated tests, requirement coverage, negative cases and defect management. |
| AI workflow, review and automation | 10% | Oversight of AI output, iterative improvement, hooks and evidence of decisions. |
| TOTAL | 100% | Project grade, before any late-submission deductions. |

### A. Working software — 10%

- A coherent, usable product that addresses the proposed problem; principal user journeys work during a live demonstration.

- Correct behavior under normal and realistic error conditions; appropriate handling of invalid inputs and failures.

- A reviewer can install/run the solution using the supplied instructions; no inaccessible dependencies or undisclosed manual steps.

### B. Presentation and defense — 10%

- Well-structured, legible slides (7 rows max!) covering problem, value, requirements, design, SDD workflow, tool integrations, verification, and lessons learned.

- Clear, reliable live demonstration; relevant examples rather than a feature list or screenshots alone.

- All team members can explain substantive decisions and respond to questions about their contributions and AI-generated results.

### C. Steering documents — 10%

- Sound judgment about persistent, cross-cutting steering context versus feature-specific requirements, design, and tasks; avoid repetition and contradictory instructions.

- Actionable code conventions, structure, naming, technology choices, testing standards, security principles, dependency policy, and UI/UX conventions where relevant.

- Explicit business rules and legal/compliance considerations relevant to the domain (for example privacy, consent, intellectual property, licensing and data retention); do not invent legal guarantees.

- Effective, accurate UML diagrams showing meaningful domain relationships; use Mermaid/UML or other diagrams only when they improve understanding, and keep diagrams synchronized with code.

- Appropriate Kiro steering inclusion modes, modularity, concise wording, maintainability, and consistency with the current repository.

### D. Requirements — 10%

- Clear, atomic, unambiguous, consistent, feasible and testable requirements; no undefined terms such as “fast,” “secure,” or “user-friendly” without measurable meaning.

- Appropriate EARS patterns for ubiquitous, event-driven, state-driven, optional and unwanted behaviors; correct triggers and system responses.

- Coverage of actors, workflows, business rules, validation, failure cases, edge cases and essential nonfunctional qualities (security, performance, accessibility, privacy as relevant).

- Explicit acceptance criteria or examples allowing objective verification; priorities, assumptions, and boundaries.

- Requirements are uniquely identifiable and linked to design, tasks and tests;

### E. Design — 10%

- Appropriate system decomposition and architecture, including components, responsibilities, dependencies, interfaces, APIs and data flows.

- Correct domain/data modeling (including UML class diagrams where relevant), persistence, error handling and external integration contracts.

- Security, access control, sensitive-data handling, deployment/operation and nonfunctional constraints considered proportionately to project risk.

- Meaningful diagrams (architecture, sequence, flow, state or deployment as appropriate), implementation-ready design detail, and explicit architectural trade-offs.

- Consistency with requirements, steering conventions, technology constraints and the delivered implementation.

### F. MCP server integration — 10%

- An MCP server supports a concrete project workflow (for example external information or development tooling) rather than being included solely for grading.

- Correct configuration, tool/resource interface selection and clear documentation of what is exposed and why.

- Justified decision to integrate an existing server or implement a new one; if custom, quality of the interface and maintainability also count.

### G. Skills — 10%

- A well-scoped, reusable Skill that solves a recurring project task.

- Correct structure and sufficient reference assets, scripts or templates.

- Justified use of an existing Skill or creation of a custom Skill where needed, with appropriate safety, permissions and maintenance considerations.

### H. Using Collaboration Tool — 10%

- Effective tracking and management of tasks, bugs, and new features. Relevant tools include Jira, Bugzilla, and similar.

- Effective and documented communication using collaborative platforms. Relevant tools include Slack, WhatsApp, and Discord.

- Effective sharing of documents and various other resources (excluding the code). Relevant tools include Slack and Discord.

- Effective use of dashboards, milestones, and project management tools to monitor progress. Relevant tools include Asana and Monday.

### I. Testing and quality assurance — 10%

- Automated unit and integration tests.

- Tests trace to acceptance criteria.

### J. AI workflow, review and automation — 10%

- Critical review of AI output (code, requirements, designs and tests), with examples of errors found.

- Appropriate Kiro hooks (if needed) or similar event-based automation to enforce useful checks or reduce repetitive tasks; demonstrate why the automation helps.

- Responsible engineering: no fabricated results, no exposed credentials or personal data, and clear identification of third-party code/assets and restrictions.

## 5. Final submission package

A ZIP file of the final project and the slides in PDF format. In addition to any other slides that are needed, the slides include:

1. Slide that summarizes your use of collaboration tools.
2. Slide that overviews one of the business aspects you had in mind during the initial phase of the project.
3. Slide that overviews the technology options you considered and explains your decision.
4. Slide that overviews the problem your project aims to solve.
5. Slide that describes the MCP in use and explains your decision to use it.
6. Slide that describes the Skill in use and explains your decision to use it.

## 6. Presentation preparation

Prepare a concise presentation and demonstration covering the problem and stakeholders; main requirements and architecture; steering/spec separation; task execution and AI oversight; MCP and Skill usage; verification evidence; live product demonstration; and key lessons. Be prepared to open actual project files, explain important decisions, and show that the submitted version matches the demonstrated system.

## 7. Assessment principles and academic integrity

- AI-generated content is permitted and expected. The team remains fully responsible for its correctness, safety, originality and compliance with applicable policies.

- Grades reward justified engineering judgment and verifiable outcomes. A complex project with weak specifications or missing tests can score below a smaller, disciplined project.

- Describe external APIs, libraries, models, data and tools accurately. Cite/attribute sources when required and respect copyright, open-source licenses, and privacy obligations.

- Each member must understand the architecture, major artifacts and their own contributions. The instructor may ask team members to explain or modify part of the solution during the defense.

- An artifact earns credit only if it can be inspected or demonstrated. Unsupported claims about testing, AI review, MCP integration or Skill effectiveness will not be credited.

Reference: Kiro documentation — https://kiro.dev/docs/ | Use course materials and the official documentation of any additional tools adopted.
