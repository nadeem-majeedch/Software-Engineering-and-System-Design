# Modules

Thirteen modules, each with a notebook, a lab, a quiz, two assignments, and a reference page.
Module 13 is the capstone.

The notebook filenames are the canonical paths; open them in `notebooks/`.

| # | Title | Notebook | Lab | Quiz | Assignments |
|---|---|---|---|---|---|
| 01 | Foundations of software engineering | `SE01_Foundations.ipynb` | `labs/lab01_foundations.md` | `quizzes/quiz01.md` | `assignments/module01.md` |
| 02 | Object-oriented design | `SE02_OOP.ipynb` | `labs/lab02_oop.md` | `quizzes/quiz02.md` | `assignments/module02.md` |
| 03 | SOLID principles | `SE03_SOLID.ipynb` | `labs/lab03_solid.md` | `quizzes/quiz03.md` | `assignments/module03.md` |
| 04 | Design patterns | `SE04_Design_Patterns.ipynb` | `labs/lab04_design_patterns.md` | `quizzes/quiz04.md` | `assignments/module04.md` |
| 05 | UML and modelling | `SE05_UML.ipynb` | `labs/lab05_uml.md` | `quizzes/quiz05.md` | `assignments/module05.md` |
| 06 | Software testing | `SE06_Testing.ipynb` | `labs/lab06_testing.md` | `quizzes/quiz06.md` | `assignments/module06.md` |
| 07 | REST API design | `SE07_REST_APIs.ipynb` | `labs/lab07_rest_api.md` | `quizzes/quiz07.md` | `assignments/module07.md` |
| 08 | FastAPI | `SE08_FastAPI.ipynb` | `labs/lab08_fastapi.md` | `quizzes/quiz08.md` | `assignments/module08.md` |
| 09 | Software architecture | `SE09_Architecture.ipynb` | `labs/lab09_architecture.md` | `quizzes/quiz09.md` | `assignments/module09.md` |
| 10 | Microservices | `SE10_Microservices.ipynb` | `labs/lab10_microservices.md` | `quizzes/quiz10.md` | `assignments/module10.md` |
| 11 | Distributed systems | `SE11_Distributed_Systems.ipynb` | `labs/lab11_distributed.md` | `quizzes/quiz11.md` | `assignments/module11.md` |
| 12 | System design | `SE12_System_Design.ipynb` | `labs/lab12_system_design.md` | `quizzes/quiz12.md` | `assignments/module12.md` |
| 13 | Capstone project | `SE13_Capstone_Project.ipynb` | `labs/lab13_capstone.md` | `quizzes/quiz13.md` | `assignments/module13.md` |

## Prerequisites between modules

```mermaid
flowchart LR
    M1[01 Foundations] --> M2[02 OOP]
    M2 --> M3[03 SOLID]
    M3 --> M4[04 Patterns]
    M2 --> M5[05 UML]
    M2 --> M6[06 Testing]
    M6 --> M7[07 REST]
    M7 --> M8[08 FastAPI]
    M4 --> M9[09 Architecture]
    M5 --> M9
    M9 --> M10[10 Microservices]
    M10 --> M11[11 Distributed]
    M11 --> M12[12 System design]
    M9 --> M13[13 Capstone]
    M12 --> M13
```

The chain is a *recommendation*, not a lock: Module 05 can follow 02 directly, and Module 12 is
useful to anyone who has finished 07.

## Integrated labs

Five cross-module labs sit at the end of the sequence and are the closest practice for the
capstone:

| Lab | Combines | Subject |
|---|---|---|
| 1 | 02–04 | Library domain redesign with patterns |
| 2 | 05, 09 | Architecture description for an existing system |
| 3 | 06–08 | Tested HTTP service, from contract to assertion |
| 4 | 10–11 | Order saga with failures, replays and compensations |
| 5 | 12 | Capacity plan defended with arithmetic |

Paths: `labs/integrated/`.

## Notebook structure (all 13)

Every notebook contains the same eighteen sections in the same order, so readers can navigate
by position:

1. Title and introduction
2. Learning objectives
3. Prerequisites
4. Core concepts
5. Real-world examples
6. Diagrams (Mermaid, rendered inline)
7. Python implementation
8. Expected output
9. Exercises
10. Common errors and how to fix them
11. Best practices
12. Summary
13. Multiple-choice questions
14. Short-answer questions
15. Scenario questions
16. Programming exercises
17. Assignment
18. Further reading

The answer keys for sections 13–15 are in `quizzes/answers/`, and the notebook does not reveal
them.
