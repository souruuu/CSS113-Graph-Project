# CSS113 Graph Project

Mini Project สำหรับทดลอง **DFS, BFS, Dijkstra, Prim และ Kruskal** บน Weighted Undirected Graph

> **สถานะ:** Repository starter / ยังไม่ได้เริ่ม Source Code ของอัลกอริทึม  
> เอกสารและ Test Data เป็น **แผนที่ทีมตกลงแล้ว** ไม่ใช่หลักฐานว่ารันโปรแกรมผ่านแล้ว

## Team Ownership

| Member | Responsibility |
|---|---|
| คนที่ 1 | Graph Data Structure, Input Validation, DFS, BFS |
| เบส | Prim, Kruskal, DSU |
| คิว | Dijkstra, Interactive CLI, Output Formatting, Integration coordination |

## Design & Tasks

- [Technical Design](docs/TECHNICAL_DESIGN.md)
- [Test Plan](docs/TEST_PLAN.md)
- [Implementation Tasks](docs/IMPLEMENTATION_TASKS.md)
- [Contribution Log Template](docs/CONTRIBUTION_LOG.md)

## Language and Environment

- Python **3.13** (team decision)
- Standard Library (no third-party runtime dependency planned)
- VS Code or another local editor + Git CLI; GitHub Browser for PR and Review

## Input Format

```text
N M
u1 v1 w1
...
uM vM wM
```

- Undirected, weighted, no self-loop, no duplicate undirected edge
- Vertex IDs: `0..N-1`; signed integer weights (negative allowed except in Dijkstra)
- File examples are available under `test_data/`

## Planned Commands — **NOT RUNNABLE YET**

These commands apply **after** the `src/` and `tests/` implementations exist:

```bash
python --version
python -m src.main test_data/sample.txt
python -m unittest discover -s tests -v
```

## Planned Output

- DFS/BFS: Visit Order + Search Tree Edges
- Dijkstra: Shortest Path + Minimum Total Weight; refuse Negative Edge
- Prim/Kruskal: MST Edges + Total Weight; explicitly report MSF for disconnected graphs

## Before Submission

Update this README with the **tested** installation steps, real run examples, actual runtime version, limitations and known issues. Provide Source Code, Test Files, PDF Report and Contribution Log as required by the course.
