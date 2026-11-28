# CSS113 Graph Project — Test Plan

แผนนี้กำหนดวิธีตรวจและ Expected Behavior ของ Core, CLI และ GUI โจทย์กำหนดอย่างน้อย 7 กรณี โครงการใช้ TC01–TC16 ตามข้อตกลงของทีม ผลที่รันจริงอยู่ใน [Test Results](TEST_RESULTS.md)

## 1. Test Strategy

- **Unit Tests** ตรวจผลลัพธ์และข้อผิดพลาดของแต่ละอัลกอริทึมตาม Shared Contracts
- **Input Tests** ตรวจการอ่านไฟล์และการปฏิเสธกราฟที่ผิดรูปแบบหรือผิดเงื่อนไข
- **Integration Tests** ตรวจการทำงานร่วมกันตั้งแต่โหลดกราฟจนถึงแสดงผลผ่าน CLI และ GUI เนสดำเนินการทดสอบระบบรวมและตรวจผลรอบสุดท้ายโดยใช้ AI ช่วย [ผลที่รันจริง](TEST_RESULTS.md)
- **Cross-check** รัน Prim และ Kruskal บนกราฟชุดเดียวกัน แล้วเทียบน้ำหนักรวมและโครงสร้าง MST/MSF กับคำตอบอ้างอิง สำหรับ Dijkstra ให้ตรวจเส้นทางและน้ำหนักกับค่าที่คำนวณจากกราฟตัวอย่าง
- **Evidence:** เก็บ `Input`, `Algorithm`, `Arguments`, `Expected`, `Actual`, `PASS/FAIL`, `Tester`, `Date` และไฟล์/ภาพถ่ายผลที่จำเป็น
- **Acceptance** ตรวจคุณสมบัติของคำตอบและ deterministic behavior ตามสัญญา กราฟที่มีเส้นทางหรือ MST ที่เหมาะที่สุดหลายแบบให้ยอมรับคำตอบที่ตรงเกณฑ์

## 2. Assignment Acceptance Cases

| ID | Input | Algorithm / Arguments | Expected outcome |
|---|---|---|---|
| TC01 | `sample.txt` | DFS start=0 | Visit `[0,1,2,4,3]`, Tree Edges `(0,1),(1,2),(2,4),(4,3)` เมื่อใช้ ascending-neighbor recursive-equivalent DFS |
| TC02 | `sample.txt` | BFS start=0 | Visit `[0,1,2,3,4]`, Tree Edges `(0,1),(0,2),(1,3),(2,4)` |
| TC03 | `disconnected.txt` | DFS/BFS start=0 | Visit เฉพาะ `{0,1,2}` และ Tree Edges 2 เส้น; ไม่เข้า `{3,4,5}` |
| TC04 | `invalid_duplicate.txt`, `invalid_self_loop.txt` | Graph Loader | ปฏิเสธไฟล์พร้อม Error ที่อ่านเข้าใจได้ |
| TC05 | `sample.txt` | Prim start=0 | `status=mst`, `component_count=1`, Edges 4 เส้น, Weight=8 |
| TC06 | `sample.txt` | Kruskal | `status=mst`, `component_count=1`, Edges 4 เส้น, Weight=8 |
| TC07 | `disconnected.txt` | Prim start=0; Kruskal | `status=msf`, Components `[[0,1,2],[3,4],[5]]`, Edges 3 เส้น, Total Weight=6 |
| TC08 | `negative.txt` | Prim start=0; Kruskal | `status=mst`, Edges 3 เส้น, Total Weight=-3 |
| TC09 | `sample.txt` | Dijkstra source=0 dest=4 | `status=success`, Path `[0,1,2,4]`, Total Weight=6 |
| TC10 | `negative.txt` | Dijkstra source=0 dest=3 | Raise `ValueError` (Negative Edge) — ไม่คืน Path |
| TC11 | `disconnected.txt` | Dijkstra source=0 dest=4 | `status=unreachable`, Path `[]`, Total Weight=`None` |
| TC12 | `tie.txt` | Dijkstra source=0 dest=3; Prim/Kruskal | Dijkstra Weight=2 และ Path ถูกต้อง; MST Weight=3, Edge Count=3; ผล tie deterministic |
| TC13 | `zero_weight.txt` | Dijkstra source=0 dest=2; Prim/Kruskal | Dijkstra Weight=0, Path `[0,1,2]`; MST Weight=0 |
| TC14 | `single_vertex.txt` | All 5 (start/source/dest=0) | DFS/BFS Visit `[0]`, Tree Edges `[]`; Dijkstra `[0]` / 0; MST empty / 0 / one component |
| TC15 | `invalid_vertex.txt`, `invalid_edge_count.txt` | Graph Loader | ปฏิเสธ Input ด้วย Error |
| TC16 | `sample.txt` | CLI interactive: all 5 | เลือก รัน และแสดงผลครบ กลับเมนูและ Exit ได้ และโหลดไฟล์ครั้งเดียวต่อ session |

> **TC07 Calculation:** Component `{0,1,2}`: weights 2 + 1 = 3; `{3,4}`: weight 3; `{5}` isolated; **Forest Total = 6**, Component Count = 3, Edge Count = 6 - 3 = 3.
>
> **TC08 Calculation:** `negative.txt` MST picks `(0,1,-4)`, `(2,3,-1)`, `(1,2,2)`; Total `-3`.

## 3. Input Files

ไฟล์ทดสอบอยู่ใน [`test_data/`](../test_data/)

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

## 5. GUI และ Runtime Coverage

| ชุดตรวจ | Expected behavior |
|---|---|
| GUI Functional | Startup, default/explicit graph, เปลี่ยน algorithm แล้วปรับช่อง arguments, Prim start, Raw output, Copy, Fit และ Inspector |
| GUI Integration | 5 algorithms × 6 valid fixtures เทียบ Graph/arguments, result dictionary, summary, formatter, vertices/edges บน Canvas และ non-mutation |
| Input และ recovery | ไฟล์ผิดยังคงกราฟเดิม, invalid parameter แสดง inline error, negative Dijkstra ปฏิเสธแล้วสลับ algorithm ได้, edit/switch/reset จัดการ stale output และ highlight |
| Interaction/Lifecycle | Repeat, resize, hit testing และ keyboard inspection รวม hidden weight, animation completion/cancellation และปิดหน้าต่างโดยไม่มี pending callbacks หรือ callback errors |
| Geometry/Raster | Deterministic layout, circular ordering, component separation, distinct positions, label placement และ selected-label priority, fractional coverage และ dense backdrop budget |
| Environment | เปิดได้บน desktop ที่มี Tk, GUI tests ที่ต้องใช้ dependency/display skip ตามสาเหตุเมื่อจำลองว่าขาดส่วนประกอบ Unexpected import/Tcl errors ยังแสดงเป็น error และ Core/CLI กับ Geometry/Raster รันได้ |
| Entrypoints และ Visual Acceptance | เปิด GUI ทั้ง default และ explicit file ปิดตามปกติ ตรวจภาพจากหน้าต่างจริงในสถานะ normal, error, compact และ dense บันทึกผู้ตรวจรับและ commit สำหรับ visual acceptance |
| CLI subprocess | รันทั้งห้า algorithms, ตรวจ load-once, invalid menu/argument/file, negative/unreachable/MSF, EOF และ oversized integer recovery พร้อม exit codes |

```bash
python -E -s -B -X utf8 -m unittest discover -s tests -v
python -E -s -B -X utf8 -m unittest discover -s tests -p "test_gui.py" -v
python -E -s -B -X utf8 -m unittest discover -s tests -p "test_gui_layout.py" -v
python -m src.main test_data/sample.txt
python -m src.gui test_data/sample.txt
```

บันทึก commit, OS, Python/Tk, command, exit code และเหตุผลของ skips ชุด focused tests เป็นส่วนหนึ่งของ full discovery ส่วน acceptance และ integration เป็นการตรวจพฤติกรรมเพิ่มเติม ดูผลที่รันแล้วใน [Test Results](TEST_RESULTS.md)

## 6. Verification Before Delivery

| งาน | เกณฑ์ตรวจ |
|---|---|
| Independent Member-Machine | สมาชิกอีกคนทำตาม README จากสำเนาใหม่ บันทึก commit, OS, Python/Tk, ผล discovery, CLI และ GUI smoke พร้อม skips หรือข้อจำกัด |
| Release Candidate | ตรวจ SHA ของ source ที่รวมเอกสารแล้ว เทียบ protected files กับ baseline ตรวจ commands, unit tests และ CLI/GUI smoke จาก candidate |
| Clean Extraction / Submission ZIP | แตก ZIP ในโฟลเดอร์ใหม่ ตรวจชื่อและองค์ประกอบตามโจทย์ รันตาม README จาก root ที่แตกออกมา และบันทึก hash ของ ZIP ที่ตรวจ |

สถานะของขั้นตอนก่อนส่งอยู่ใน [Implementation Status](IMPLEMENTATION_TASKS.md) การรันบนเครื่องสมาชิกอีกคนยังไม่ได้ดำเนินการ
