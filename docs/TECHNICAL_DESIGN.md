# CSS113 Graph Project — Technical Design

อธิบายสถาปัตยกรรมและ Shared Contracts ที่ใช้กับ [Technical Baseline หลัง PR #10](https://github.com/souruuu/CSS113-Graph-Project/commit/f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb) ผลยืนยันการทำงานอยู่ใน [Test Results](TEST_RESULTS.md)

## 1. ขอบเขตจากโจทย์และข้อตกลงของทีม

### Official Assignment

เอกสาร `CSS113_Graph_Project.pdf` กำหนดงานกลุ่ม 3 คน 15 คะแนน (15% ของรายวิชา) โปรแกรมอ่าน weighted undirected graph จากไฟล์ข้อความและปฏิเสธ self-loop และ duplicate undirected edge ทีมพัฒนา DFS, BFS, Dijkstra, Prim และ Kruskal โดยใช้โครงสร้างข้อมูลมาตรฐานได้ ส่วน logic ของอัลกอริทึมอยู่ในโค้ดของโครงการ

โจทย์ให้เลือกอัลกอริทึมและระบุจุดยอดผ่านเมนูหรืออาร์กิวเมนต์คำสั่งได้ โปรแกรมนี้รับชื่อไฟล์ผ่านอาร์กิวเมนต์ของ CLI แล้วให้ผู้ใช้เลือกอัลกอริทึมและกรอกจุดยอดผ่านเมนู โดยมี GUI เป็นทางเลือก DFS/BFS แสดงชื่ออัลกอริทึม visit order และ search-tree edges, Dijkstra แสดง path และน้ำหนักต่ำสุด และ Prim/Kruskal แสดง MST edges กับ total weight โปรแกรมแยก Input, Processing และ Output และต้องมี test cases อย่างน้อย 7 กรณี

โจทย์กำหนด Source Code และ dependency list, README, ชุดข้อมูลทดสอบ, PDF Report ไม่เกิน 10 หน้าไม่รวมภาคผนวก, Contribution Log และ ZIP หนึ่งชุดต่อกลุ่ม พร้อมอ้างอิงและเปิดเผยการใช้ AI ตามจริง ติดตามกำหนดการและงานส่งใน [Implementation Status](IMPLEMENTATION_TASKS.md)

### Team Design Decisions

- ใช้ Python 3.13 กับ Standard Library และกำหนด Vertex ID เป็น `0..N-1` กับน้ำหนักจำนวนเต็มมีเครื่องหมาย
- ใช้ adjacency list และ canonical edge list ร่วมกัน ให้ algorithms รับ `Graph` แล้วคืน dictionaries เพื่อแยกการคำนวณจาก UI
- เมื่อกราฟไม่เชื่อมต่อกัน ทีมกำหนดให้ Prim และ Kruskal คืน MSF ที่ครอบคลุมทุกคอมโพเนนต์ รวมถึงจุดยอดโดดเดี่ยว
- CLI เป็นส่วนส่งมอบแรก ทีมอนุมัติ Tkinter GUI เป็น optional extension ภายหลังใน [PR #9](https://github.com/souruuu/CSS113-Graph-Project/pull/9) แล้วปรับเป็น Modern Graph Explorer ใน [PR #10](https://github.com/souruuu/CSS113-Graph-Project/pull/10)
- CLI และ GUI ใช้ loader, algorithms ทั้งห้า และ `format_result()` ชุดเดียวกัน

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

ฟิลด์หลักของ `Graph`

```python
class Graph:
    n: int
    adjacency: list[list[tuple[int, int]]]  # adjacency[u] = [(v, w), ...]
    edges: list[tuple[int, int, int]]      # (u, v, w) where u < v
```

- `adjacency` เก็บ Edge สองทิศทางเพื่อเดินกราฟ แต่ `edges` เก็บเพียง **หนึ่งครั้ง** ต่อคู่จุดยอด
- ปรับ `(u, v, w)` ให้ `u < v` ก่อนจัดเก็บใน `edges`
- เรียง `adjacency[u]` ตาม `neighbor vertex ID` จากน้อยไปมากเพื่อให้ DFS/BFS deterministic
- `build_graph(n, edges)` และ `load_graph(path)` ต้องใช้ validation rules เดียวกัน
- เนสดูแล Graph Core การเปลี่ยนรูปแบบข้อมูลที่ใช้ร่วมกันต้องตกลงกับเบสและคิวก่อน

## 3. Shared Function Contracts

ทุกฟังก์ชัน Algorithm **ไม่รับ input จากคีย์บอร์ด**, **ไม่ print**, **ไม่แก้ Graph ที่รับมา**; คืนข้อมูลที่มีชื่อฟิลด์แน่นอน

| Function | Parameters | Return |
|---|---|---|
| `build_graph(n, edges)` | `n: int`, iterable of `(u,v,w)` | `Graph` |
| `load_graph(path)` | path to `.txt` | `Graph` |
| `dfs(graph, start)` | `Graph`, `int` | `{"visit_order": list[int], "tree_edges": list[tuple[int,int]]}` |
| `bfs(graph, start)` | `Graph`, `int` | รูปแบบเดียวกับ `dfs` |
| `dijkstra(graph, source, destination)` | `Graph`, `int`, `int` | `{"status": "success"\|"unreachable", "path": list[int], "total_weight": int\|None}` |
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
- `load_graph()` รายงานปัญหาการอ่านหรือแปลงไฟล์ด้วย `ValueError` พร้อมข้อความอธิบายสาเหตุ CLI และ GUI จับข้อผิดพลาดนี้เพื่อแสดงให้ผู้ใช้ทราบ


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

## 6. CLI, GUI และ Shared Formatter

```mermaid
flowchart LR
    CLI["CLI: src/main.py"] --> Loader["File input: src/graph.py"]
    GUI["GUI controller: src/gui.py"] --> Loader
    Loader --> Model["Graph: adjacency and edges"]
    CLI --> Algorithms["DFS, BFS, Dijkstra, Prim, Kruskal"]
    GUI --> Algorithms
    Model --> Algorithms
    Algorithms --> Results["Result dictionaries"]
    Results --> Formatter["Shared formatter: src/display.py"]
    Formatter --> Terminal["CLI output"]
    Formatter --> Raw["GUI raw output"]
    Results --> View["GUI summary and retained canvas"]
    View --> Layout["gui_layout.py"]
    View --> Raster["gui_raster.py"]
```

`src/main.py` โหลดกราฟหนึ่งครั้งแล้ววนเมนู รับ start สำหรับ DFS/BFS/Prim และ source/destination สำหรับ Dijkstra ส่วน Kruskal ใช้กราฟที่โหลดไว้และไม่ต้องระบุจุดเริ่มต้น `format_result(algorithm, arguments, result)` คืนข้อความให้ทั้งสอง entrypoints กรณี CLI เปิดไฟล์ไม่ได้จะเขียน error ไปที่ stderr และคืน exit `1` ส่วน input หรือ algorithm errors แจ้งสาเหตุแล้วกลับเมนู การเลือก `0` หรือ EOF ออกจาก session ด้วย exit `0`

| GUI module | ความรับผิดชอบ |
|---|---|
| [`src/gui.py`](../src/gui.py) | Application state, controls, file selection, argument validation, algorithm dispatch, Fit, structured summary, raw output, clipboard และ animation lifecycle |
| [`src/gui_view.py`](../src/gui_view.py) | Tkinter/ttk widgets, retained Canvas items, hit testing, resize scheduling, image cache และ resource cleanup |
| [`src/gui_layout.py`](../src/gui_layout.py) | Deterministic component layout, circular ordering และการวาง weight labels โดยให้ priority กับเส้นที่เลือก |
| [`src/gui_raster.py`](../src/gui_raster.py) | Bounded raster tiles, fractional coverage, PNG encoding และ dense-edge backdrop ภายใต้ pixel budget |

GUI คงกราฟและผลเดิมเมื่อเปิดไฟล์ใหม่ไม่สำเร็จ การแก้ argument ที่เกี่ยวข้องหรือสลับ algorithm ล้างผลและ highlight ที่หมดอายุ ส่วน Reset highlight ล้างการเน้นกราฟและเก็บผลข้อความไว้ `GraphWindow` แปลงผล algorithms เป็นลำดับสำหรับ renderer โดย MST/MSF animation เล่นตามรายการ `edges` ที่จัดเรียงใน result dictionary จึงเป็น **Result Visualization** และไม่ได้บันทึก trace ของ heap หรือ DSU ขณะคำนวณ

## 7. Time และ Space Complexity

ให้ `V` เป็นจำนวนจุดยอด `E` เป็นจำนวนเส้นเชื่อม `C` เป็นจำนวน components และ `d(v)` เป็น degree ของจุดยอด `v` ตารางนับ operation ของข้อมูลขนาดปกติ ใช้ expected O(1) สำหรับ `set`/`dict` และนับพื้นที่เพิ่มเติมรวมผลลัพธ์โดยไม่นับ `Graph` ที่รับมา

| ส่วน | Time bound จาก implementation | พื้นที่เพิ่มเติมและเหตุผล |
|---|---|---|
| `build_graph()` / `load_graph()` | O(V + E + Σ d(v) log(d(v) + 1)) สำหรับการสร้างกราฟและเรียง adjacency รวมถึงเวลาอ่าน/แปลงข้อความสำหรับ loader | O(V + E) สำหรับกราฟและ validation state โดย loader เก็บ records ก่อนส่งให้ builder |
| DFS / BFS | O(Vᵣ + Eᵣ) สำหรับ component ที่เข้าถึงจาก `start` | O(Vᵣ) สำหรับ visited, explicit stack frames หรือ `deque` และ search tree |
| Dijkstra | O(V + E log(E + 2)) กรณีทั่วไปจากการตรวจ negative edges ทั้งกราฟ สร้าง arrays และ push/skip stale heap entries | O(V + E) สำหรับ distance, predecessor, path และ heap |
| Prim | O(V log(V + 1) + E log(E + 2) + VC) เป็นขอบเขตบนสำหรับ heap, การเรียงผล และการสแกนหา component ใหม่ | O(V + E) สำหรับ heap, visited และ forest output การเริ่มค้นจาก vertex 0 ใหม่ระหว่าง components ทำให้ต้นทุนสแกนแตะ O(V²) เมื่อมี isolated vertices จำนวนมาก |
| Kruskal / DSU | O(E log(E + 2) + (V + E) α(V)) จากการเรียง edges และ DSU operations แบบ amortized โดย component lists ถูกสร้างตาม Vertex ID และเรียงตามสมาชิกตัวแรกที่อยู่ในลำดับแล้ว | O(V + E) สำหรับ DSU, สำเนา edges ที่เรียงแล้ว และผล forest |

`Vᵣ`, `Eᵣ` คือขนาดของ component ที่เข้าถึง และ `α` คือ inverse Ackermann function สำหรับ path compression กับ union by size ค่าใช้จ่าย GUI เพิ่มตาม geometry, จำนวน canvas items และขนาด raster ภายใต้ budget จึงวัดแยกจาก algorithm runtime

## 8. โมดูลและการทดสอบ

- เนสพัฒนา [`graph.py`](../src/graph.py) และ [`traversal.py`](../src/traversal.py) รวมถึงแก้ปัญหา GUI รุ่นแรกและปรับ GUI รุ่นปัจจุบัน
- เบสพัฒนา [`prim.py`](../src/prim.py), [`kruskal.py`](../src/kruskal.py) และ [`dsu.py`](../src/dsu.py)
- คิวพัฒนา [`dijkstra.py`](../src/dijkstra.py), [`main.py`](../src/main.py), [`display.py`](../src/display.py) เชื่อมอัลกอริทึมเข้ากับ CLI และพัฒนา GUI รุ่นแรก
- [`tests/`](../tests/) และ [`test_data/`](../test_data/) ครอบคลุม TC01–TC16, GUI, geometry/raster และ environment behavior ดู [Test Plan](TEST_PLAN.md), [Test Results](TEST_RESULTS.md) และ [Contribution Log](CONTRIBUTION_LOG.md)

## 9. Change Control

การเปลี่ยน `Graph`, API signatures, result fields, error behavior หรือ deterministic ordering ต้องตกลงกับทีมและปรับเอกสารผ่าน PR สำหรับงานส่งให้เก็บหลักฐานที่มี baseline, environment, expected/actual และผลรันจริง รายการ review และ workflow exceptions บันทึกใน [Contribution Log](CONTRIBUTION_LOG.md)

## 10. Known Limitations

- การสร้างแคชสำหรับกราฟหนาแน่นเพิ่มเวลาในการวาดครั้งแรก เมื่อทดสอบการปรับขนาดหน้าต่างด้วยกราฟ 50 จุดยอดและ 400 เส้นเชื่อม โปรแกรมใช้เวลาไม่เกิน 150 ms ตามเป้าหมาย 3 จาก 5 ครั้ง โดยใช้เวลาสูงสุด 237.901 ms [PR #10 — Risk](https://github.com/souruuu/CSS113-Graph-Project/pull/10)
- Dense graph อาจมี native aliasing และซ่อน weight labels บางส่วน Inspector อ่านค่า edge ที่ซ่อนได้ ใช้ scroll หรือ Fit-to-view เมื่อต้องการพื้นที่เพิ่มบนหน้าต่างขนาดเล็กหรือกราฟหนาแน่น
- Native Visual Acceptance ใช้ Windows ส่วนผล Linux ที่รายงานใช้ Xvfb ตามรายละเอียดใน [Test Results](TEST_RESULTS.md#reported-pre-merge-linux-verification)
- การแปลงน้ำหนักจำนวนเต็มที่มีจำนวนหลักสูงมากเป็นข้อความอาจชน Python integer-to-string limit CLI และ GUI แสดง error และรองรับการรันต่อ [Python 3.13 — Integer string conversion](https://docs.python.org/3.13/library/stdtypes.html#integer-string-conversion-length-limitation)
