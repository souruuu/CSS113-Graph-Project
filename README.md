# CSS113 Graph Project

โปรแกรมสำหรับโหลด **weighted undirected graph** จากไฟล์ข้อความ แล้วทดลอง DFS, BFS, Dijkstra, Prim และ Kruskal ผ่าน CLI หรือ Tkinter GUI โครงงานนี้จัดทำสำหรับรายวิชา CSS113 — Data Structures & Algorithms

## เริ่มใช้งาน

ติดตั้ง Python **3.13** หากบัญชี GitHub มีสิทธิ์เข้าถึง Repository ให้ clone และเปิดโฟลเดอร์โครงการด้วยคำสั่งนี้

```bash
git clone https://github.com/souruuu/CSS113-Graph-Project.git
cd CSS113-Graph-Project
```

หากได้รับ ZIP จากทีม ให้แตกไฟล์แล้วเปิด Terminal ในโฟลเดอร์ที่มี `src/`, `tests/` และ `test_data/` จากนั้นตรวจเวอร์ชัน Python และลองรัน CLI

```bash
python --version
python -m src.main test_data/sample.txt
```

CLI ใช้ Python Standard Library และรันได้บน Terminal ส่วน GUI ต้องมี Tkinter/Tcl/Tk และเปิดหน้าต่างเดสก์ท็อปได้ ใช้ `python -m tkinter` เพื่อตรวจว่าเปิดหน้าต่างทดสอบได้และดูเวอร์ชัน Tcl/Tk ปิดหน้าต่างนั้นก่อนเปิด GUI ของโครงการ ทั้งสองแบบใช้เฉพาะไลบรารีมาตรฐานของ Python [Python 3.13 — Tkinter](https://docs.python.org/3.13/library/tkinter.html)

```bash
python -m tkinter
python -m src.gui
python -m src.gui test_data/sample.txt
```

## รูปแบบไฟล์กราฟ

ไฟล์ UTF-8 เริ่มด้วย `N M` ซึ่งระบุจำนวนจุดยอดและเส้นเชื่อม ตามด้วย `M` บรรทัดในรูป `u v w` โดย `u` และ `v` เป็น Vertex ID ในช่วง `0..N-1` และ `w` เป็นน้ำหนักจำนวนเต็ม ตัวอย่างนี้มาจากโจทย์อาจารย์ [sample.txt](test_data/sample.txt)

```text
5 6
0 1 2
0 2 5
1 2 1
1 3 4
2 4 3
3 4 2
```

โปรแกรมข้ามบรรทัดว่างและตรวจจำนวนเส้นเชื่อม ช่วง Vertex ID, self-loop และคู่เส้นเชื่อมซ้ำทั้งสองทิศทาง ไฟล์รองรับน้ำหนักศูนย์และติดลบ ส่วน Dijkstra ปฏิเสธกราฟที่มีเส้นเชื่อมติดลบ

สำหรับกราฟเชื่อมต่อ Prim และ Kruskal คืน **Minimum Spanning Tree (MST)** หากกราฟไม่เชื่อมต่อ จะคืน **Minimum Spanning Forest (MSF)** ซึ่งรวมต้นไม้ของแต่ละคอมโพเนนต์และจุดยอดโดดเดี่ยว ในกราฟไม่เชื่อมต่อ DFS/BFS สำรวจเฉพาะคอมโพเนนต์ของจุดเริ่มต้น ส่วน Dijkstra รายงานเมื่อไปไม่ถึงปลายทาง

## CLI and GUI

| Algorithm | ค่าที่กรอก | ผลหลัก |
|---|---|---|
| DFS / BFS | Start vertex | Visit order และ search-tree edges |
| Dijkstra | Source และ destination | Shortest path และ total weight |
| Prim | Start vertex | MST/MSF edges และ total weight |
| Kruskal | — | MST/MSF edges และ total weight |

CLI โหลดไฟล์ครั้งเดียว เลือกเมนู `1`–`5` เพื่อรัน และ `0` เพื่อออก ลองเลือก `3` แล้วกรอก `0` และ `4` บน `sample.txt` จะได้เส้นทาง `0 → 1 → 2 → 4` น้ำหนักรวม `6`

GUI เปิด `sample.txt` เมื่อไม่ระบุไฟล์ หรือเลือกไฟล์ผ่าน **Open graph file...** และ **Example graphs** จากนั้นเลือกอัลกอริทึม กรอกค่าที่เปิดให้แก้ และกด **Run** ดูผลสรุปและ **Raw output** พร้อมคัดลอกข้อความได้ ใช้ **Fit to view**, scroll หรือ **Inspector** ในกราฟหนาแน่น โดย Inspector รับ Vertex ID หรือคู่ปลายเส้นเชื่อม เช่น `0-1`

![หน้าต่าง Graph Visualizer จริงบน Windows แสดงเส้นทาง Dijkstra น้ำหนักรวม 6](docs/images/gui-normal.png)

กราฟหนาแน่นอาจใช้เวลาวาดครั้งแรกเพิ่มขึ้นและซ่อนป้าย weight บางส่วนเพื่อให้อ่านกราฟได้ง่ายขึ้น ค่าเหล่านั้นยังตรวจได้ผ่าน Inspector ดูข้อจำกัดด้าน resize, Prim และการแสดงจำนวนเต็มที่ยาวมากใน [Technical Design](docs/TECHNICAL_DESIGN.md#10-known-limitations)

## ทดสอบและอ่านโค้ด

```bash
python -B -m unittest discover -s tests -v
```

รันบน desktop ที่เปิด Tkinter ได้เพื่อครอบคลุม GUI widget tests ชุดที่ทดสอบบน Windows ใช้ CPython 3.13.12 / Tcl/Tk 8.6.12 ดูวิธีทดสอบและผลจริงใน [Test Plan](docs/TEST_PLAN.md) และ [Test Results](docs/TEST_RESULTS.md)

| โฟลเดอร์ | เนื้อหา |
|---|---|
| [`src/`](src/) | Graph Core, Algorithms, CLI, Formatter และ GUI |
| [`tests/`](tests/) | Unit tests ของ Core, CLI, GUI, Geometry และ Raster |
| [`test_data/`](test_data/) | กราฟตัวอย่างและไฟล์สำหรับทดสอบ invalid input |
| [`docs/`](docs/) | สถาปัตยกรรม แผนและผลทดสอบ สถานะงาน และหลักฐานการแบ่งงาน |

## Team and References

เนส (Nes, `souruuu`) ออกแบบระบบ พัฒนา Graph Core, Loader และ DFS/BFS แก้และปรับ GUI และทดสอบระบบรวม เบส (Base, `RUGUMI`) พัฒนา Prim, Kruskal และ DSU คิว (Q, `acacex`) พัฒนา Dijkstra, CLI, การจัดรูปแบบผล เชื่อมอัลกอริทึมกับ CLI และพัฒนา GUI รุ่นแรก [Contribution Log](docs/CONTRIBUTION_LOG.md)

ข้อกำหนดอ้างอิง `CSS113_Graph_Project.pdf` เอกสารโจทย์สองหน้าของรายวิชา ส่วนเอกสาร Python ใช้ประกอบคำอธิบายเครื่องมือมาตรฐานใน Repository นี้ [Heap queue](https://docs.python.org/3.13/library/heapq.html) · [Deque](https://docs.python.org/3.13/library/collections.html#collections.deque) · [Tkinter](https://docs.python.org/3.13/library/tkinter.html)

สมาชิกทั้งสามคนใช้ Codex ช่วยพัฒนาและปรับปรุงโค้ด แก้ไขข้อผิดพลาด และจัดทำชุดทดสอบ ดูรายละเอียดเพิ่มเติมที่ [AI Assistance](docs/CONTRIBUTION_LOG.md#ai-assistance)
