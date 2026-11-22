# CSS113 Graph Project — Implementation Tasks & Ownership

> **Status:** Tasks planned; no implementation claimed.  
> **Team:** คนที่ 1 — Graph/DFS/BFS · เบส — Prim/Kruskal/DSU · คิว — Dijkstra/CLI

## 1. Milestones และ Dependency

### M0 — Repository & Interface Baseline (ทำร่วมกันก่อนแยก Branch)

- [ ] ทุกคนเข้าถึง GitHub Repository กลางและสามารถ `git clone` ได้
- [ ] บันทึก `docs/TECHNICAL_DESIGN.md` และ `docs/TEST_PLAN.md` ใน `main` ผ่าน PR
- [ ] ตกลง Graph fields, exact function names, result dictionaries, negative/disconnected behavior — **ตาม TECHNICAL_DESIGN.md**
- [ ] จัด Root Directory และ `src/__init__.py` ให้ import ชุดเดียวกันได้
- [ ] เลือก Python 3.13 พร้อมตรวจ `python --version` บนเครื่องสมาชิก

### M1 — Parallel Development

**คนที่ 1 — คุณ: Graph Core + Traversal**

- [ ] `src/graph.py`: Graph structure, build_graph, load_graph, input validation
- [ ] `src/traversal.py`: DFS explicit frames, BFS queue, correct tree edges
- [ ] Unit tests: valid input, duplicate/self-loop/invalid vertex, DFS/BFS sample, disconnected
- [ ] Report notes: Graph representation, loader, DFS/BFS

**คนที่ 2 — เบส: MST**

- [ ] `src/dsu.py`: find/union, path compression, union by size
- [ ] `src/prim.py`: heap, starting vertex, deterministic ties, MSF across Components
- [ ] `src/kruskal.py`: canonical/sorted Edges, DSU, MST/MSF
- [ ] Unit tests: sample weight 8, negative -3, disconnected forest weight 6, ties, single vertex
- [ ] Report notes: Prim, Kruskal, DSU and correctness

**คนที่ 3 — คิว: Dijkstra + CLI**

- [ ] `src/dijkstra.py`: priority queue, predecessor path reconstruction, global negative-edge guard, unreachable
- [ ] `src/main.py`: interactive menu for 5 algorithms, argument validation, repeat/exit behavior
- [ ] `src/display.py`: display results consistently without algorithm printing
- [ ] Unit tests: sample path 0→1→2→4 weight 6, unreachable, negative rejection, tie, zero-weight
- [ ] Report notes: Dijkstra and CLI

> ทุกคนสามารถใช้ `Graph` fixture ตาม Contract ที่ตกลงกันเพื่อพัฒนา Algorithm ไปพร้อมกัน ไม่ต้องรอให้ Graph Loader หรือ CLI เสร็จทั้งหมด

### M2 — Integration & Review

- [ ] ทุกคนเปิด PR ของงานตัวเอง พร้อมวิธีทดสอบและหลักฐาน
- [ ] PR จากคุณ → คิว Review; PR จากเบส → คุณ Review; PR จากคิว → เบส Review
- [ ] คิวประสาน Integration Test ผ่านเมนูทั้ง 5; แต่ละคนแก้บั๊กในโมดูลตนเอง
- [ ] ตรวจ no regression กับ `test_data/sample.txt`
- [ ] หากจำเป็นต้องเปลี่ยน Graph/Function Contract ให้เปลี่ยนเอกสารผ่าน PR ก่อนหรือพร้อมกัน

### M3 — Documentation & Delivery

- [ ] README บันทึกเวอร์ชันภาษา, วิธีติดตั้ง, วิธีรัน, Input, ตัวอย่างคำสั่งที่ทำตามได้จริง
- [ ] จัด Test Report พร้อม Input/Expected/Actual/PASS-FAIL **จากการรันจริง** อย่างน้อย 7 กรณี
- [ ] จัด Report PDF ไม่เกิน 10 หน้าไม่รวมภาคผนวก (Design, Data Structures, Algorithms, Tests, Limitations, References)
- [ ] Contribution Log: ชื่อ/รหัส/บทบาท/ชิ้นงาน/หลักฐาน PR & Commits ของทั้งสามคน
- [ ] อ้างอิงแหล่งข้อมูลและ AI Usage ตามจริง
- [ ] ตรวจ ZIP `CSS113_Project_<student-id>.zip` (แทนที่ `<student-id>` ด้วยรหัสนักศึกษาตัวแทนกลุ่ม)
- [ ] ทดลองรันตาม README บนเครื่องอย่างน้อยหนึ่งเครื่องที่ไม่ใช่เครื่องผู้เขียน
- [ ] ซ้อมสาธิตประมาณ 15 นาทีและตอบคำถามข้าม Algorithm

## 2. Suggested GitHub Issues / Branches

| Issue / Scope | Owner | Branch suggestion | Reviewer |
|---|---|---|---|
| Graph model + loader | คุณ | `feature/graph-loader` | คิว |
| DFS/BFS | คุณ | `feature/dfs-bfs` | คิว |
| DSU / Kruskal | เบส | `feature/kruskal-dsu` | คุณ |
| Prim | เบส | `feature/prim` | คุณ |
| Dijkstra | คิว | `feature/dijkstra` | เบส |
| CLI / display | คิว | `feature/cli` | เบส |
| Integration Tests | คิวประสาน / ทุกคนร่วม | `test/integration` | คุณ + เบส |
| README + Report | ทั้งทีม | `docs/readme-report` หรือแยกตามหัวข้อ | อีกคนตรวจ |

## 3. Definition of Done (สำหรับ Issue/PR ทุกชิ้น)

- [ ] Implementation ตรงกับ `TECHNICAL_DESIGN.md`
- [ ] Tests ของงานนั้นผ่านและบอกคำสั่งที่ใช้รันได้
- [ ] ผลลัพธ์รวมไม่มี regression; ไม่แอบเปลี่ยน Contract
- [ ] Commit เป็นงานจริงจากบัญชีของสมาชิกที่ทำ
- [ ] PR มี Summary, Tests, Known Issues, Reviewer อย่างน้อย 1 คน
- [ ] Merge เข้า `main` หลัง Review และอัปเดต Issue/Checklist

## 4. Local Git + GitHub Web (ไม่ใช้ GitHub Desktop)

```bash
# clone ครั้งแรก
git clone <repository-url>
cd CSS113-Graph-Project

# เริ่ม Issue ใหม่
git switch main
git pull --ff-only origin main
git switch -c feature/dfs-bfs

# พัฒนาและรันทดสอบใน local VS Code/Terminal
git status
git add src/traversal.py tests/
git commit -m "feat: implement DFS and BFS"
git push -u origin feature/dfs-bfs
```

หลัง Push: เปิด `github.com` → สร้าง Pull Request (`base: main`, `compare: feature/dfs-bfs`) → ขอ Review → แก้ Feedback → Merge ผ่าน Browser → เริ่ม Issue ถัดไปจาก `main` ล่าสุด

> ในตัวอย่าง `git add` ต้องเปลี่ยน path ให้ตรงกับไฟล์ที่มีจริง; อย่า Commit ผลทดสอบหรือกล่าวอ้างว่า PASS หากยังไม่ได้ทดสอบ

## 5. งานที่ยังต้องรอข้อมูลภายนอก (ไม่ขวางการเขียนโค้ด)

- วันส่ง ช่องทางส่ง และตารางสาธิตจากอาจารย์
- หากมีคำชี้แจงเพิ่มเติมเกี่ยวกับ Input และ MSF ให้ปรับเอกสารกับโค้ดตามคำสั่งอาจารย์ก่อนส่ง
