# CSS113 Graph Project — Test Plan

> **Status:** Test design only. **ยังไม่ได้รัน Algorithm/Test Suite**; อย่ากรอก PASS จนกว่าจะมีผลทดสอบจริง  
> **Teacher minimum:** อย่างน้อย 7 Test Cases โดยระบุ Input และ Algorithm ที่ทดสอบ; ทีมเสนอ 16 กรณีเพื่อครอบคลุมกรณีพิเศษที่ตกลงแล้ว

## 1. Test Strategy

- **Unit Tests:** เจ้าของ Algorithm รับผิดชอบ; ตรวจ output contract และ exception
- **Input Tests:** คนที่ 1 รับผิดชอบ Graph Loader และ Validation
- **Integration Tests:** คิวประสาน ทุกคนช่วยรัน/ตรวจ; ทดสอบการเรียก Algorithm ผ่าน CLI
- **Cross-check:** เบสเทียบ Prim/Kruskal บนกราฟเดียวกัน; คิวตรวจ Dijkstra กับ expected distance ที่ตรวจด้วยมือ
- **Evidence:** เก็บ `Input`, `Algorithm`, `Arguments`, `Expected`, `Actual`, `PASS/FAIL`, `Tester`, `Date` และไฟล์/ภาพถ่ายผลที่จำเป็น
- **Acceptance:** คำตอบถูกต้องตามคุณสมบัติ ไม่บังคับรูปแบบ Path/MST เพียงแบบเดียวเมื่อหลายคำตอบถูกต้อง

## 2. Test Cases ที่ต้องทำ

| ID | Input | Algorithm / Arguments | Expected outcome | Owner |
|---|---|---|---|---|
| TC01 | `sample.txt` | DFS start=0 | Visit `[0,1,2,4,3]`, Tree Edges `(0,1),(1,2),(2,4),(4,3)` เมื่อใช้ ascending-neighbor recursive-equivalent DFS | คุณ |
| TC02 | `sample.txt` | BFS start=0 | Visit `[0,1,2,3,4]`, Tree Edges `(0,1),(0,2),(1,3),(2,4)` | คุณ |
| TC03 | `disconnected.txt` | DFS/BFS start=0 | Visit เฉพาะ `{0,1,2}` และ Tree Edges 2 เส้น; ไม่เข้า `{3,4,5}` | คุณ |
| TC04 | `invalid_duplicate.txt`, `invalid_self_loop.txt` | Graph Loader | ปฏิเสธไฟล์พร้อม Error ที่อ่านเข้าใจได้ | คุณ |
| TC05 | `sample.txt` | Prim start=0 | `status=mst`, `component_count=1`, Edges 4 เส้น, Weight=8 | เบส |
| TC06 | `sample.txt` | Kruskal | `status=mst`, `component_count=1`, Edges 4 เส้น, Weight=8 | เบส |
| TC07 | `disconnected.txt` | Prim start=0; Kruskal | `status=msf`, Components `[[0,1,2],[3,4],[5]]`, Edges 3 เส้น, Total Weight=6 | เบส |
| TC08 | `negative.txt` | Prim start=0; Kruskal | `status=mst`, Edges 3 เส้น, Total Weight=-3 | เบส |
| TC09 | `sample.txt` | Dijkstra source=0 dest=4 | `status=success`, Path `[0,1,2,4]`, Total Weight=6 | คิว |
| TC10 | `negative.txt` | Dijkstra source=0 dest=3 | Raise `ValueError` (Negative Edge) — ไม่คืน Path | คิว |
| TC11 | `disconnected.txt` | Dijkstra source=0 dest=4 | `status=unreachable`, Path `[]`, Total Weight=`None` | คิว |
| TC12 | `tie.txt` | Dijkstra source=0 dest=3; Prim/Kruskal | Dijkstra Weight=2 และ Path ถูกต้อง; MST Weight=3, Edge Count=3; ผล tie deterministic | คิว+เบส |
| TC13 | `zero_weight.txt` | Dijkstra source=0 dest=2; Prim/Kruskal | Dijkstra Weight=0, Path `[0,1,2]`; MST Weight=0 | คิว+เบส |
| TC14 | `single_vertex.txt` | All 5 (start/source/dest=0) | DFS/BFS Visit `[0]`, Tree Edges `[]`; Dijkstra `[0]` / 0; MST empty / 0 / one component | ทุกคน |
| TC15 | `invalid_vertex.txt`, `invalid_edge_count.txt` | Graph Loader | ปฏิเสธ Input ด้วย Error | คุณ |
| TC16 | `sample.txt` | CLI interactive: all 5 | เลือก/รัน/แสดงผลครบ; ย้อนกลับเมนูได้; Exit ได้ | คิว+ทุกคน |

> **TC07 Calculation:** Component `{0,1,2}`: weights 2 + 1 = 3; `{3,4}`: weight 3; `{5}` isolated; **Forest Total = 6**, Component Count = 3, Edge Count = 6 - 3 = 3.
>
> **TC08 Calculation:** `negative.txt` MST picks `(0,1,-4)`, `(2,3,-1)`, `(1,2,2)`; Total `-3`.

## 3. Input Files

Fixture files exist in `test_data/`:

| Filename | Scope |
|---|---|
| `sample.txt` | Example from teacher's PDF |
| `disconnected.txt` | 3 Components (one isolated Vertex) |
| `negative.txt` | Negative Edges allowed for MST; rejected by Dijkstra |
| `tie.txt` | Equal alternative paths and equal-weight MST |
| `zero_weight.txt` | Zero-weight shortest path / MST |
| `single_vertex.txt` | `N=1 M=0` |
| `invalid_duplicate.txt` | Duplicate undirected pair |
| `invalid_self_loop.txt` | Self-loop |
| `invalid_vertex.txt` | Out-of-range Vertex ID |
| `invalid_edge_count.txt` | Declared M does not match available records |

## 4. Property Checks (ต้องมีนอกจาก Expected Weight)

### DFS / BFS

- `visit_order` ไม่มี Vertex ซ้ำ, เริ่มต้นด้วย `start`
- ทุก `tree_edge` เป็น Edge จริงใน Graph
- จำนวน `tree_edges` = `len(visit_order) - 1` สำหรับ Component ของ `start`
- การเดินเป็นไปตาม Neighbor Order ที่ตกลงไว้

### Dijkstra

- Path ถ้า `success` ต้องเริ่ม source และจบ destination
- ทุกคู่ Vertex ติดกันใน Path ต้องมี Edge จริงและ Weight รวมตรง Total Weight
- `unreachable` ต้องคืน `path=[]`, `total_weight=None`
- Negative Edge ต้องทำให้เกิด `ValueError` ก่อนคำนวณ ไม่ใช่คืน `unreachable`
- เมื่อมีหลาย Shortest Paths ให้ตรวจ minimum distance เป็นหลัก; ไม่ยึดว่าต้องเป็นรูปแบบเดียวเสมอ

### Prim / Kruskal

- `component_count` ถูกต้อง รวม isolated Vertices
- Selected Edges ไม่มี Cycle; ทุก Component เชื่อมครบ; จำนวน Edges = `N-component_count`
- `total_weight` เท่าผลรวม Selected Edge Weights
- บนกราฟเดียวกัน Prim และ Kruskal ต้องมี minimum total เท่ากัน
- `status=mst` iff `component_count=1`; ไม่เช่นนั้น `status=msf`

## 5. Test Execution และ Evidence

```bash
# เมื่อมี Source และ Unit Tests แล้ว (รันที่ Repository root)
python -m unittest discover -s tests -v

# เมื่อมี CLI แล้ว
python -m src.main test_data/sample.txt
```

ตารางรายงานผลหลังรันจริง (ตัวอย่าง Template):

| Test ID | Input | Algorithm | Expected | Actual | Result | Tester / Date |
|---|---|---|---|---|---|---|
| TC01 | sample.txt | DFS(0) | Visit & Tree Edges ตาม TC01 | **Not run** | **Not run** | — |
| TC05 | sample.txt | Prim(0) | Weight=8 | **Not run** | **Not run** | — |
| TC09 | sample.txt | Dijkstra(0,4) | Weight=6 | **Not run** | **Not run** | — |

**หมายเหตุ:** การทดสอบที่สำเร็จจะต้องมีหลักฐานจากโปรแกรมจริง ไม่ถือว่า Fixture ถูกต้องเท่ากับ Algorithm ทำงานผ่าน
