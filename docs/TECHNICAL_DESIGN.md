# CSS113 Graph Project — Technical Design

> **Status:** Team-approved design baseline (2026-11-23)  
> **Scope:** Implementation contract for the three-person team. This is a **design document**, not evidence that the code has been implemented or tested.  
> **Members:** คนที่ 1: Graph Core + DFS/BFS · เบส: Prim/Kruskal/DSU · คิว: Dijkstra/CLI/Integration

## 1. ขอบเขตจากโจทย์ และข้อตกลงเพิ่มเติม

### 1.1 ข้อกำหนดในเอกสารอาจารย์ (`CSS113_Graph_Project.pdf`)

- งานกลุ่ม **3 คน**, **15 คะแนน (15%)**; สมาชิกทุกคนต้องมีส่วนร่วมและอธิบายได้
- รับ **weighted undirected graph** จากไฟล์ข้อความ; ห้าม self-loop และ duplicate undirected edge
- ทำ **DFS, BFS, Dijkstra, Prim, Kruskal** ด้วยตนเอง; ใช้ List/Queue/Stack/Priority Queue มาตรฐานได้ แต่ห้ามใช้ฟังก์ชันสำเร็จรูปเพื่อคำนวณ Algorithm แทน
- DFS/BFS: รับจุดเริ่มต้น และแสดง **ชื่อวิธี + Visit Order + Search Tree Edges**
- Dijkstra: รับต้นทาง/ปลายทาง และแสดง **Path + Minimum Total Weight**
- Prim: รับจุดเริ่มต้น และแสดง **MST Edges + Total Weight**
- Kruskal: ไม่รับจุดเริ่มต้น และแสดง **MST Edges + Total Weight**
- ผู้ใช้เลือก Algorithm ผ่าน Menu หรือ Command-line Arguments; **GUI ไม่บังคับ**
- แยกส่วน Input, Processing, Output; ทดสอบอย่างน้อย **7 กรณี**; จัดทำ README, Test Data, PDF Report ไม่เกิน 10 หน้า (ไม่รวมภาคผนวก), Contribution Log และ ZIP ส่งกลุ่มละหนึ่งชุด
- หากใช้ AI ต้องระบุเครื่องมือและลักษณะการใช้งาน พร้อมเข้าใจและอธิบายโค้ดที่ส่งได้
- วันส่ง ช่องทางส่ง และตารางสาธิต **ยังไม่ระบุในไฟล์โจทย์**

### 1.2 ข้อตกลงของทีม (ไม่ใช่ข้อบังคับอาจารย์)

- Python **3.13**, Standard Library เป็นหลัก (`collections.deque`, `heapq`, `unittest`)
- เขียน/รันโปรแกรมบนเครื่องด้วย VS Code หรือ Editor ที่ถนัด; ใช้ **Git CLI** สำหรับ Version Control และ **GitHub Browser** สำหรับ Issues, PR, Review, Merge (**ไม่ใช้ GitHub Desktop**)
- CLI Menu; **ไม่สร้าง GUI ใน First Version**
- Graph Class แบบเล็ก + Adjacency List + Edge List; Vertex IDs `0..N-1`; Weight เป็น signed integer รวม 0 และค่าติดลบ
- รองรับ Disconnected Graph; Prim/Kruskal คืน **MSF** หากไม่มี MST ของกราฟทั้งหมด พร้อมระบุสถานะให้ชัด
- DFS/BFS เรียงเพื่อนบ้านจาก Vertex ID น้อยไปมาก; DFS ใช้ Explicit Stack Frames; ผลลัพธ์มีลำดับแน่นอน
- Dijkstra ปฏิเสธ **กราฟใดก็ตามที่มี Negative Edge** และแจ้ง Error; DFS/BFS/Prim/Kruskal ทำงานกับน้ำหนักติดลบได้
- ผลลัพธ์ของ Algorithm เป็นข้อมูล (Dictionary) ไม่ `print()` ภายใน; CLI เป็นผู้แสดงผล
- Deterministic tie-breaking แต่การทดสอบตรวจ **คุณสมบัติของคำตอบ** ด้วย ไม่ยึด Edge/Path รูปแบบเดียวในกรณีที่มีหลายคำตอบถูกต้อง

> **การรอคำยืนยันจากอาจารย์ (ไม่ใช่ blocker):** รูปแบบการให้คะแนน MSF กรณีกราฟไม่เชื่อมต่อ และวันส่ง/ช่องทางส่ง หากอาจารย์กำหนดขอบเขตน้ำหนัก/ID ต่างออกไป ให้ปรับเอกสารก่อนแก้โค้ด

## 2. Input Contract และ Graph Validation

### 2.1 ไฟล์นำเข้า

```
N M
u1 v1 w1
u2 v2 w2
...
uM vM wM
```

- บรรทัดแรกที่ไม่ว่างต้องเป็นจำนวนเต็ม `N M` **2 ค่า**; แต่ละ Edge เป็นจำนวนเต็ม `u v w` **3 ค่า**
- อ่านไฟล์ UTF-8; อนุญาตช่องว่างหลายตัวและบรรทัดว่าง (ข้ามบรรทัดว่าง); **ไม่รองรับ comment ในไฟล์**
- ต้องมี Edge Records (บรรทัดที่ไม่ว่าง) เท่ากับ `M` **พอดี**; ห้ามข้อมูลส่วนเกิน
- `N >= 1`, `0 <= M <= N*(N-1)//2`; `u, v ∈ {0, ..., N-1}`
- ห้าม `u == v` และห้ามคู่ซ้ำ ไม่ว่าจะเป็น `(u,v)` หรือ `(v,u)`
- `w` เป็น **จำนวนเต็มมีเครื่องหมาย** (`...,-2,-1,0,1,2,...`); Loader **ไม่ปฏิเสธ Negative Weight**
- Error ที่ต้องแจ้ง: เปิดไฟล์ไม่ได้, Header/Edge ไม่ถูกต้อง, Edge Count ไม่ตรง, Vertex อยู่นอกช่วง, Self-loop, Duplicate Edge
- กราฟไม่เชื่อมต่อ, `N=1 M=0` และกราฟไร้เส้นเชื่อม **อนุญาต**

ตัวอย่างไฟล์มาตรฐานจากโจทย์ (`test_data/sample.txt`):

```
5 6
0 1 2
0 2 5
1 2 1
1 3 4
2 4 3
3 4 2
```

### 2.2 Data Model

แนวคิดโครงสร้าง (`pseudo Python`, ไม่ใช่ source code):

```python
class Graph:
    n: int
    adjacency: list[list[tuple[int, int]]]  # adjacency[u] = [(v, w), ...]
    edges: list[tuple[int, int, int]]      # (u, v, w) where u < v
```

- `adjacency` เก็บ Edge สองทิศทางเพื่อเดินกราฟ แต่ `edges` เก็บเพียง **หนึ่งครั้ง** ต่อคู่จุดยอด
- ปรับ `(u, v, w)` ให้ `u < v` ก่อนจัดเก็บใน `edges`
- เรียง `adjacency[u]` ตาม `neighbor vertex ID` จากน้อยไปมากเพื่อให้ DFS/BFS deterministic
- อนุญาตให้ `Graph` มี helper read-only เช่น `has_negative_edge` แต่ห้ามแยกข้อมูลจนเกิดหลายแหล่งความจริง
- `build_graph(n, edges)` และ `load_graph(path)` ต้องใช้ validation rules เดียวกัน
- **เจ้าของ Graph/Core:** คนที่ 1; เปลี่ยนรูปแบบข้อมูลหลังเริ่มงานต้องแจ้งเบสและคิวก่อน

## 3. Function Contracts (ตกลงก่อนเปิด Feature Branch)

ทุกฟังก์ชัน Algorithm **ไม่รับ input จากคีย์บอร์ด**, **ไม่ print**, **ไม่แก้ Graph ที่รับมา**; คืนข้อมูลที่มีชื่อฟิลด์แน่นอน

| Function | Parameters | Return |
|---|---|---|
| `build_graph(n, edges)` | `n: int`, iterable of `(u,v,w)` | `Graph` |
| `load_graph(path)` | path to `.txt` | `Graph` |
| `dfs(graph, start)` | `Graph`, `int` | `{"visit_order": list[int], "tree_edges": list[tuple[int,int]]}` |
| `bfs(graph, start)` | `Graph`, `int` | รูปแบบเดียวกับ `dfs` |
| `dijkstra(graph, source, destination)` | `Graph`, `int`, `int` | `{"status": "success"|"unreachable", "path": list[int], "total_weight": int|None}` |
| `prim(graph, start)` | `Graph`, `int` | `MSTResult` ตามด้านล่าง |
| `kruskal(graph)` | `Graph` | `MSTResult` ตามด้านล่าง |

`MSTResult` เป็น Dictionary รูปแบบเดียวกันสำหรับ Prim/Kruskal:

```python
{
    "status": "mst" | "msf",
    "edges": [(u, v, w), ...],  # canonical u < v; sorted by (w, u, v) for display
    "total_weight": int,
    "component_count": int,
    "components": [[vertex_id, ...], ...]  # each sorted ascending; order by smallest vertex
}
```

**Contract รายกรณี:**

- DFS/BFS: `visit_order` เริ่มที่ `start` เสมอ; `tree_edges` เป็น `(parent, child)` ตามลำดับที่พบ; สำรวจเฉพาะ Component ของจุดเริ่มต้น
- Dijkstra: `success` คืน Path จาก source ถึง destination และน้ำหนักรวม; `source == destination` บนกราฟไม่มี Negative Edge คืน `[source]`, `0`; `unreachable` คืน `[]`, `None`
- Dijkstra: กราฟมี Negative Edge แม้เพียงเส้นเดียว → **raise `ValueError`** พร้อมข้อความแจ้งว่า Algorithm ใช้ไม่ได้; ให้ตรวจทั้งกราฟก่อนการคำนวณ (รวมกรณี source == destination)
- Prim/Kruskal: ถ้ากราฟเชื่อมต่อ `component_count=1`, `status="mst"`; ไม่เชื่อมต่อ `component_count>1`, `status="msf"`; ต้องไม่แสดง MSF ว่าเป็น MST
- `components` ต้องรวม **isolated vertices**; `N=1, M=0` เป็น MST ที่มี Edge 0 เส้น, Total Weight 0
- Invalid start/source/destination → `ValueError` (ไม่คืนค่า `unreachable` เพราะเป็น parameter error)
- Input File / Graph Parse Error → `ValueError` แบบอ่านข้อความได้ หรือ `GraphInputError(ValueError)` หากทีมใช้ subclass เดียวกัน; CLI ต้องจับและแสดงผลอย่างเหมาะสม

**หมายเหตุ:** รูปแบบข้อมูลข้างต้นเป็น **design contract** ไม่ใช่ implementation; ไม่จำเป็นต้องสร้าง dataclass/Result class เพิ่ม เว้นแต่มีเหตุผลและทีมอนุมัติ

## 4. Determinism / Tie-breaking

- DFS/BFS: พิจารณาเพื่อนบ้าน `vertex ID` น้อยก่อน
- DFS: ใช้ **explicit DFS frames** เก็บสถานะของเพื่อนบ้านที่กำลังเดิน เพื่อให้ Visit Order และ Tree Edges ตรงกับ Recursive DFS ที่ไล่เพื่อนบ้านจากน้อยไปมาก; Mark Visited เมื่อพบจุดยอดเป็นครั้งแรก
- BFS: Mark Visited **เมื่อ enqueue**; เก็บ Tree Edge เฉพาะตอนค้นพบ Vertex ใหม่
- Dijkstra: `heapq` เลือก `(distance, vertex_id)` จากน้อยไปมาก, ข้าม stale heap entry; Relax เฉพาะเมื่อ `new_distance < old_distance` (เสมอกันไม่เปลี่ยน Parent); **ไม่ได้รับประกันว่า Path เป็น lexicographically smallest** แต่ได้ Shortest Path ที่ถูกต้องและ deterministic
- Prim: ใช้ heap โดยเรียง Candidate Edge ตาม `(weight, min(u,v), max(u,v))`; เริ่มจาก `start` ก่อน; หาก Component แรกสิ้นสุดแต่ยังมี Vertex ไม่ถูกเยี่ยมชม เริ่ม Component ใหม่จาก Vertex ID ต่ำสุดที่เหลือ
- Kruskal: เรียง Edges ตาม `(weight, u, v)` หลัง canonicalize; ใช้ DSU แบบ Path Compression + Union by Size
- MSTResult `edges` เรียง `(weight, u, v)` เพื่อแสดงผลอย่างสม่ำเสมอ ไม่จำเป็นต้องเป็นลำดับที่เลือกจริงตอน Prim ทำงาน
- Tests สำหรับเส้นทาง/MST ที่มีหลายคำตอบต้องตรวจน้ำหนักและความถูกต้องของโครงสร้าง ไม่ปฏิเสธคำตอบเพียงเพราะเส้นทาง/ชุด Edge ต่างกัน

## 5. Behavior Matrix สำหรับกรณีพิเศษ

| สถานการณ์ | DFS/BFS | Dijkstra | Prim/Kruskal |
|---|---|---|---|
| Graph connected | สำรวจครบตาม Start | Shortest Path | MST |
| Graph disconnected | สำรวจเฉพาะ Component ของ Start | `unreachable` เมื่อไปไม่ถึง | MSF ทุก Component + warning ว่า MST ทั้งกราฟไม่มี |
| Negative Edge | ทำงานได้ (ไม่ใช้ Weight ใน traversal) | `ValueError` ก่อนคำนวณ | ทำงานได้ |
| Zero Weight | ทำงานได้ | ทำงานได้ | ทำงานได้ |
| Equal-weight alternatives | deterministic traversal | shortest valid path; deterministic tie | valid min-weight MST/MSF; deterministic tie |
| Single vertex | เยี่ยมชม Vertex เดียว, ไม่มี Tree Edge | Path `[0]`, weight `0` | MST, Edges `[]`, weight `0`, components `[[0]]` |
| Invalid Vertex ID | `ValueError` | `ValueError` | `ValueError` สำหรับ Prim start (Kruskal ไม่มี start) |
| Invalid Input File | Loader ปฏิเสธก่อนเรียก Algorithm | เช่นเดียวกัน | เช่นเดียวกัน |

## 6. CLI / Output / Error Handling

**First Version:** Interactive CLI ที่โหลดไฟล์ 1 ครั้ง แล้ววนเมนูได้หลาย Algorithm:

```text
python -m src.main test_data/sample.txt

1. DFS
2. BFS
3. Dijkstra
4. Prim
5. Kruskal
0. Exit
```

- CLI รับ Start Vertex สำหรับ DFS/BFS/Prim; Source + Destination สำหรับ Dijkstra; Kruskal ไม่ถาม Start
- CLI แสดง algorithm name, arguments และข้อมูลผลลัพธ์ครบตามโจทย์; คิวเป็นเจ้าของการจัดรูปแบบ Output
- โหลดไฟล์ผิด: แจ้งสาเหตุและจบโปรแกรมด้วย non-zero exit code; กรอกเมนู/Vertex ผิด: แจ้งเหตุผลแล้วกลับไปให้เลือกใหม่ ไม่ทำให้โปรแกรม crash
- Dijkstra บน Negative Graph: แจ้ง `Dijkstra cannot process negative edge weights.` และให้เลือก Algorithm อื่นได้
- MST: แสดง Edges + Total Weight; MSF: เพิ่ม `Graph is disconnected; MST does not exist`, Component Count และรวม isolated vertices
- No Path: แสดง `No path found` ไม่พิมพ์ Weight เป็นค่าที่ทำให้เข้าใจว่าเป็น 0
- ไม่ต้องทำ GUI, Graph Visualization, Export หรือการคำนวณด้วยไลบรารี Graph สำเร็จรูป

## 7. Module Boundaries และ Ownership

```text
CSS113-Graph-Project/
├── README.md                   # initial scaffold; update before release
├── docs/
│   ├── TECHNICAL_DESIGN.md     # this contract
│   ├── TEST_PLAN.md            # cases, expected results, evidence
│   └── IMPLEMENTATION_TASKS.md # owners, sequencing, DoD
├── src/
│   ├── __init__.py
│   ├── graph.py                # คนที่ 1: Graph + validation + loader
│   ├── traversal.py            # คนที่ 1: DFS/BFS
│   ├── prim.py                 # เบส
│   ├── kruskal.py              # เบส
│   ├── dsu.py                  # เบส
│   ├── dijkstra.py             # คิว
│   ├── display.py              # คิว
│   └── main.py                 # คิว: CLI/menu
├── tests/                      # each owner writes algorithm tests; คิว coordinates integration
└── test_data/                  # text fixtures
```

- Python Module Imports แนะนำ `from src.graph import ...` และรันจาก **root ของ Repository** ด้วย `python -m src.main ...`
- Test command เมื่อมี test code แล้ว: `python -m unittest discover -s tests -v`
- การเปลี่ยนสัญญา `Graph`, Function Return หรือ Error Behavior ต้องแจ้งทีมและแก้เอกสารก่อน Merge PR ที่กระทบหลายคน

## 8. Testing / Quality Gates

- มี Test Cases อย่างน้อย **7** ตาม PDF; ทีมเสนอ **12+** โดยทดสอบ positive, negative, disconnected, zero-weight, ties, isolated, invalid input และ CLI integration
- แต่ละกรณีเก็บ `Test ID`, `Input File`, `Algorithm`, `Arguments`, `Expected`, `Actual`, `PASS/FAIL`, `Tester`
- เจ้าของแต่ละ Algorithm ต้องเขียน Unit Tests ในส่วนตนเอง; คิวประสาน Integration แต่ทุกคนช่วยตรวจ
- Gate ก่อน Merge: tests ที่เกี่ยวข้องผ่าน, ไม่เกิด regression, PR มี Summary/How tested/Reviewer, มี peer review อย่างน้อยหนึ่งคน
- ผลลัพธ์ที่ยังไม่ได้รันทดสอบจริงต้องระบุ **Not run** ห้ามเขียนว่า PASS ล่วงหน้า
- MST/MSF checks: ไม่มี Cycle; ครอบคลุม Vertex ทุก Component; จำนวน Selected Edges = `N - component_count`; น้ำหนักเท่าผลรวม Edges และเท่าค่าต่ำสุดที่ตรวจสอบไว้
- Dijkstra checks: Path ต่อกันด้วย Edge จริง, Total Weight ตรงผลรวม, เป็นน้ำหนักที่น้อยที่สุด; ตรวจ `unreachable` และ `ValueError` แยกกัน
- DFS/BFS checks: Visit Order ไม่ซ้ำ, Tree Edges จำนวน `visited_vertices - 1` สำหรับ Component จาก Start, Edge จริงและเชื่อมในต้นไม้ค้นหา

## 9. Git / Collaboration

- Code editor/runtime **บนเครื่อง**; Git ผ่าน Terminal (`git switch`, `git add`, `git commit`, `git push`); GitHub **Browser** สำหรับ Issue/PR/Review/Merge; **ไม่ใช้ GitHub Desktop**
- Branch ใหม่จาก `main` ล่าสุด **ตามงานย่อย**, เช่น `feature/graph-loader`, `feature/dfs-bfs`, `feature/prim`, `feature/kruskal-dsu`, `feature/dijkstra`, `feature/cli`
- ห้าม push ตรงเข้า `main` ตามกติกาทีม; ขอ Review 1 คนก่อน Merge; ใช้แต่ละบัญชี GitHub ของตนเอง
- คนที่ 1 ดูแล Graph Contract; เบสดูแล MST; คิวดูแล Dijkstra และ CLI; ทุกคน Review, Test, Document ร่วมกัน

## 10. รายงาน / การใช้ AI / สิ่งที่ยังไม่ได้ทำ

- รายงาน PDF **ไม่เกิน 10 หน้า ไม่รวมภาคผนวก** และต้องมี Design, Data Structure, Algorithm, Test Results, Limitations, References
- README ต้องมี Python version, setup/run/test commands, Input Format และตัวอย่างที่ทำตามได้ (ปรับจาก scaffold หลังเขียนโค้ด)
- Contribution Log ต้องมีชื่อ รหัส หน้าที่ และหลักฐาน เช่น Commit/PR/Work Log
- ระบุ AI tools และลักษณะการใช้ตามจริง; ห้ามกล่าวอ้างว่าทีมเขียน/รันทดสอบสิ่งที่ยังไม่ได้ทำ
- ยังไม่รวม Source Code Implementation, Unit Tests หรือผลรันทดสอบใด ๆ ในชุดเอกสารนี้

## 11. Change Control

เอกสารนี้เป็น **baseline ที่ทีมยอมรับ** สำหรับเริ่มพัฒนา หากพบว่าข้อกำหนดอาจารย์ขัดกับสมมติฐาน หรือพบปัญหาจริง ให้เปิด Issue อธิบายเหตุผล ทางเลือก และผลกระทบ แล้ว Update เอกสารพร้อม PR ก่อนเปลี่ยน Public Contract
