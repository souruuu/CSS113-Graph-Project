# CSS113 Graph Project — Contribution Log

บันทึกงานที่ตรวจสอบได้จาก GitHub และหลักฐาน Verification ใช้ชื่อเรียกทีมและบัญชี GitHub สำหรับ Repository ส่วนชื่อจริง รหัสนักศึกษา และการจับคู่ Base/Q จะยืนยันในฉบับส่งงาน

## Team and Responsibilities

| Alias | GitHub | งานหลัก |
|---|---|---|
| Member 1 / Owner | `souruuu` | Graph Core, Loader, Validation, DFS/BFS, GUI Findings Resolution และ Redesign/Stabilization |
| Base (เบส) | `RUGUMI` | Prim, Kruskal และ DSU |
| Q (คิว) | `acacex` | Dijkstra, CLI, Output Formatting, Integration Coordination และ Original GUI |

ชื่อจริงที่จับคู่กับ Base และ Q อยู่ในสถานะ **Pending Owner Confirmation**

## Work Evidence

| Merge date (Bangkok) | สมาชิก / งาน | ไฟล์ที่เกี่ยวข้อง | PR / Head / Merge | หลักฐานทดสอบ |
|---|---|---|---|---|
| 2026-11-23 | Member 1 · Graph Core | `src/graph.py`, `tests/test_graph.py` | [#2](https://github.com/souruuu/CSS113-Graph-Project/pull/2) · [`093f041`](https://github.com/souruuu/CSS113-Graph-Project/commit/093f041ec2594503c685ca8bf71b8b6ac4edbe61) · [`75e5776`](https://github.com/souruuu/CSS113-Graph-Project/commit/75e57769462829e38f4d5b1f5995833a5004712b) | Graph Builder, canonical edges และ adjacency |
| 2026-11-25 | Member 1 · File Loader / Validation | `src/graph.py`, `tests/test_loader.py`, `test_data/` | [#5](https://github.com/souruuu/CSS113-Graph-Project/pull/5) · [`328b335`](https://github.com/souruuu/CSS113-Graph-Project/commit/328b335c6a2d59f486681a0c4867d570a3d02cd4) · [`bfe64b4`](https://github.com/souruuu/CSS113-Graph-Project/commit/bfe64b4f75435372d63b5972080de2093627bc17) | อ่าน UTF-8 และปฏิเสธ invalid fixtures |
| 2026-11-25 | Member 1 · DFS / BFS | `src/traversal.py`, `tests/test_traversal.py` | [#6](https://github.com/souruuu/CSS113-Graph-Project/pull/6) · [`69d678f`](https://github.com/souruuu/CSS113-Graph-Project/commit/69d678f062a94bac7224e2991dc692233117daed) · [`93e69c0`](https://github.com/souruuu/CSS113-Graph-Project/commit/93e69c07b138f2b850643184abf9e2c99f59e245) | Traversal order, search tree และ invalid start |
| 2026-11-25 | Base · Prim | `src/prim.py`, `tests/test_prim.py` | [#7](https://github.com/souruuu/CSS113-Graph-Project/pull/7) · [`4d269c9`](https://github.com/souruuu/CSS113-Graph-Project/commit/4d269c95ba5b8aa86855308cccf73990c9187a95) · [`123b1d7`](https://github.com/souruuu/CSS113-Graph-Project/commit/123b1d7d8baa13bcdc81859e8b1166f3802b660e) | MST/MSF, Prim start และ isolated vertices |
| 2026-11-25 | Base · Kruskal / DSU | `src/kruskal.py`, `src/dsu.py`, `tests/test_kruskal.py` | [#8](https://github.com/souruuu/CSS113-Graph-Project/pull/8) · [`6767e30`](https://github.com/souruuu/CSS113-Graph-Project/commit/6767e30b3cef9a4b3a1f806b47524f074dbf1eaf) · [`4b0bb4c`](https://github.com/souruuu/CSS113-Graph-Project/commit/4b0bb4ca164ac0a9bb533d0cb04e09bf6b2b210f) | MST/MSF, DSU, path compression และ union by size |
| 2026-11-25 | Q · Dijkstra | `src/dijkstra.py`, `tests/test_dijkstra.py` | [#3](https://github.com/souruuu/CSS113-Graph-Project/pull/3) · [`a26756c`](https://github.com/souruuu/CSS113-Graph-Project/commit/a26756c587ae849d015e148cbddbb8da8b6f397a) · [`3ac65f1`](https://github.com/souruuu/CSS113-Graph-Project/commit/3ac65f1c4e8b0cea9b2a6a65ab28ab0dfde11300) | Path, unreachable, negative edge และ tie |
| 2026-11-25 | Q · CLI / Display | `src/main.py`, `src/display.py`, `tests/test_cli_display.py` | [#4](https://github.com/souruuu/CSS113-Graph-Project/pull/4) · [`b3e96d2`](https://github.com/souruuu/CSS113-Graph-Project/commit/b3e96d26393ae957f27042d4e9e46508a4386643) · [`0e46a4a`](https://github.com/souruuu/CSS113-Graph-Project/commit/0e46a4abf01aa92344d8a80f594b067ef80004c4) | เมนู, formatting, EOF, load-once และ TC16 |
| 2026-11-26 | Q + Member 1 · Original GUI | `src/gui.py`, `tests/test_gui.py` | [#9](https://github.com/souruuu/CSS113-Graph-Project/pull/9) · [`0335555`](https://github.com/souruuu/CSS113-Graph-Project/commit/03355551acc9281e2c5521b12e0297d1d3cc1579) · [`a6d3f60`](https://github.com/souruuu/CSS113-Graph-Project/commit/a6d3f606fbc0eef7058fd563191516b91ced2274) | GUI รุ่นแรกและ regression ของ Prim start, hover และ headless behavior |
| 2026-11-28 | Member 1 · GUI Redesign / Stabilization | `src/gui.py`, `src/gui_view.py`, `src/gui_layout.py`, `src/gui_raster.py`, `tests/test_gui.py`, `tests/test_gui_layout.py` | [#10](https://github.com/souruuu/CSS113-Graph-Project/pull/10) · [`2a51cc1`](https://github.com/souruuu/CSS113-Graph-Project/commit/2a51cc1ca0f81e0994dd2fc49fa74938965d30ba) · [`f87ea13`](https://github.com/souruuu/CSS113-Graph-Project/commit/f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb) | GUI integration, geometry/raster, lifecycle และ GR-01 |

Head คือ revision สุดท้ายของ branch ที่ merge ในแต่ละ PR แถว PR #9 บันทึกงาน Original GUI ของ Q และ findings resolution ของ Owner ตาม handoff และ commit `0335555` สำหรับ PR #10 revision ที่ Owner รับภาพและพฤติกรรมคือ [f85c7cd](https://github.com/souruuu/CSS113-Graph-Project/commit/f85c7cdd55bbde7b9fffc79a6d30b010b3af0b21) จากนั้น head `2a51cc1` แก้ GR-01 ใน test guard และเพิ่ม regression coverage ผลรวมล่าสุดอยู่ใน [Test Results](TEST_RESULTS.md)

## Review History

| PR | GitHub Review Submission ที่ตรวจพบ | หมายเหตุ |
|---|---|---|
| [#2](https://github.com/souruuu/CSS113-Graph-Project/pull/2) | ไม่มี Review Submission ที่พบ | มีหลักฐาน merge ใน PR |
| [#5](https://github.com/souruuu/CSS113-Graph-Project/pull/5) | `acacex` (Q) approved | Loader approval |
| [#6](https://github.com/souruuu/CSS113-Graph-Project/pull/6) | `acacex` (Q) approved | Traversal approval จากบัญชีเดียว |
| [#7](https://github.com/souruuu/CSS113-Graph-Project/pull/7) | `souruuu` (Member 1) approved | Owner approval พร้อม verification note |
| [#8](https://github.com/souruuu/CSS113-Graph-Project/pull/8) | `souruuu` (Member 1) approved | Owner approval พร้อม verification note |
| [#3](https://github.com/souruuu/CSS113-Graph-Project/pull/3) | `RUGUMI` (Base), `souruuu` (Member 1) approved | Dijkstra approval และ technical review note |
| [#4](https://github.com/souruuu/CSS113-Graph-Project/pull/4) | `RUGUMI` (Base), `souruuu` (Member 1) approved | CLI approval และ focused re-review |
| [#9](https://github.com/souruuu/CSS113-Graph-Project/pull/9) | `souruuu` (Member 1) approved | Owner approval หลังแก้ findings |
| [#10](https://github.com/souruuu/CSS113-Graph-Project/pull/10) | ไม่มี Review Submission ที่พบ | Owner Visual Acceptance และ AI-assisted review ตาม handoff |

Workflow exception ของ PR #9 คือ Member 1 รับช่วงแก้ findings และเทสต์ร่วมกับ Codex แล้วให้ Owner approval โดยไม่มี human peer review จากสมาชิกอีกคน สำหรับ PR #10 มี Owner Visual Acceptance, independent AI-assisted technical review และ focused re-review ตาม handoff Owner เลือกข้าม human peer review และ GitHub ไม่แสดง Review Submission ใน PR นั้น

## AI Assistance

ทีมใช้ **ChatGPT** และ **Codex** ช่วยระดมแนวคิด วางแผนและออกแบบทางเทคนิค รวมถึง implementation assistance, code review, debugging, test development และ verification หลักฐาน PR #9 และ #10 ระบุ Codex ในงาน GUI findings, Redesign, test guard และการทดสอบ รอบ Verification และ Documentation ใช้ Codex ตรวจ source/evidence รันคำสั่ง และจัดทำเอกสารให้ Owner ตรวจรับ รายละเอียดการใช้ AI รายบุคคลของ Base และ Q ยังรอการยืนยันจากสมาชิก

แหล่งอ้างอิงสำหรับคำอธิบายทางเทคนิคอยู่ใน [README](../README.md#team-and-references) ทีมจะยืนยันรายการแหล่งข้อมูลที่ใช้จริงและบทบาทของสมาชิกอีกครั้งสำหรับรายงานวิชาการ
