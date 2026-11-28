# CSS113 Graph Project — Contribution Log

บันทึกผลงานและการตรวจงานที่ยืนยันได้จากประวัติ Git, GitHub PR และผลทดสอบของโครงการ

## สมาชิกและผลงาน

| สมาชิก | GitHub | งานที่ทำ |
|---|---|---|
| เนส (Nes) | `souruuu` | วางแผนและออกแบบระบบ พัฒนา Graph Core, Loader, Validation และ DFS/BFS แก้ปัญหา GUI รุ่นแรก ปรับ GUI ทดสอบระบบรวม ตรวจสอบระบบรอบสุดท้าย และจัดทำเอกสารฉบับส่งมอบ |
| เบส (Base) | `RUGUMI` | พัฒนา Prim, Kruskal และ DSU เขียน unit tests ของส่วนนี้และตรวจ PR ตามที่บันทึกไว้ด้านล่าง |
| คิว (Q) | `acacex` | พัฒนา Dijkstra, CLI และตัวจัดรูปแบบผล เชื่อมอัลกอริทึมเข้ากับ CLI พัฒนา GUI รุ่นแรก เขียน unit tests และตรวจ PR ตามที่บันทึกไว้ด้านล่าง |

การจับคู่ชื่อจริงของเบสและคิวยังรอการยืนยันสำหรับฉบับส่งงาน

## งานพัฒนา

| วันที่ merge (เวลาไทย) | สมาชิกและงาน | ไฟล์ที่เกี่ยวข้อง | PR / Head / Merge | ขอบเขตการทดสอบ |
|---|---|---|---|---|
| 2026-11-23 | เนส · Graph Core | `src/graph.py`, `tests/test_graph.py` | [#2](https://github.com/souruuu/CSS113-Graph-Project/pull/2) · [`093f041`](https://github.com/souruuu/CSS113-Graph-Project/commit/093f041ec2594503c685ca8bf71b8b6ac4edbe61) · [`75e5776`](https://github.com/souruuu/CSS113-Graph-Project/commit/75e57769462829e38f4d5b1f5995833a5004712b) | Graph Builder, canonical edges และ adjacency |
| 2026-11-25 | เนส · File Loader / Validation | `src/graph.py`, `tests/test_loader.py`, `test_data/` | [#5](https://github.com/souruuu/CSS113-Graph-Project/pull/5) · [`328b335`](https://github.com/souruuu/CSS113-Graph-Project/commit/328b335c6a2d59f486681a0c4867d570a3d02cd4) · [`bfe64b4`](https://github.com/souruuu/CSS113-Graph-Project/commit/bfe64b4f75435372d63b5972080de2093627bc17) | อ่าน UTF-8 และปฏิเสธ invalid fixtures |
| 2026-11-25 | เนส · DFS / BFS | `src/traversal.py`, `tests/test_traversal.py` | [#6](https://github.com/souruuu/CSS113-Graph-Project/pull/6) · [`69d678f`](https://github.com/souruuu/CSS113-Graph-Project/commit/69d678f062a94bac7224e2991dc692233117daed) · [`93e69c0`](https://github.com/souruuu/CSS113-Graph-Project/commit/93e69c07b138f2b850643184abf9e2c99f59e245) | Traversal order, search tree และ invalid start |
| 2026-11-25 | เบส · Prim | `src/prim.py`, `tests/test_prim.py` | [#7](https://github.com/souruuu/CSS113-Graph-Project/pull/7) · [`4d269c9`](https://github.com/souruuu/CSS113-Graph-Project/commit/4d269c95ba5b8aa86855308cccf73990c9187a95) · [`123b1d7`](https://github.com/souruuu/CSS113-Graph-Project/commit/123b1d7d8baa13bcdc81859e8b1166f3802b660e) | PR รายงาน Prim unit tests 7/7 บน Python 3.13 |
| 2026-11-25 | เบส · Kruskal / DSU | `src/kruskal.py`, `src/dsu.py`, `tests/test_kruskal.py` | [#8](https://github.com/souruuu/CSS113-Graph-Project/pull/8) · [`6767e30`](https://github.com/souruuu/CSS113-Graph-Project/commit/6767e30b3cef9a4b3a1f806b47524f074dbf1eaf) · [`4b0bb4c`](https://github.com/souruuu/CSS113-Graph-Project/commit/4b0bb4ca164ac0a9bb533d0cb04e09bf6b2b210f) | เพิ่มเทสต์ Kruskal และ DSU รายละเอียดและผลที่รายงานอยู่ใน PR |
| 2026-11-25 | คิว · Dijkstra | `src/dijkstra.py`, `tests/test_dijkstra.py` | [#3](https://github.com/souruuu/CSS113-Graph-Project/pull/3) · [`a26756c`](https://github.com/souruuu/CSS113-Graph-Project/commit/a26756c587ae849d015e148cbddbb8da8b6f397a) · [`3ac65f1`](https://github.com/souruuu/CSS113-Graph-Project/commit/3ac65f1c4e8b0cea9b2a6a65ab28ab0dfde11300) | PR รายงาน unit tests ของ Dijkstra และ Graph Core บน Python 3.14.0 |
| 2026-11-25 | คิว · CLI / Display | `src/main.py`, `src/display.py`, `tests/test_cli_display.py` | [#4](https://github.com/souruuu/CSS113-Graph-Project/pull/4) · [`b3e96d2`](https://github.com/souruuu/CSS113-Graph-Project/commit/b3e96d26393ae957f27042d4e9e46508a4386643) · [`0e46a4a`](https://github.com/souruuu/CSS113-Graph-Project/commit/0e46a4abf01aa92344d8a80f594b067ef80004c4) | เพิ่มเทสต์ CLI และตัวจัดรูปแบบผล PR รายงาน smoke test ผ่านเมนูทั้ง 5 อัลกอริทึม |
| 2026-11-26 | คิว · GUI รุ่นแรก และเนส · แก้ปัญหาและเพิ่มเทสต์ | `src/gui.py`, `tests/test_gui.py` | [#9](https://github.com/souruuu/CSS113-Graph-Project/pull/9) · [`0335555`](https://github.com/souruuu/CSS113-Graph-Project/commit/03355551acc9281e2c5521b12e0297d1d3cc1579) · [`a6d3f60`](https://github.com/souruuu/CSS113-Graph-Project/commit/a6d3f606fbc0eef7058fd563191516b91ced2274) | คิวพัฒนา GUI รุ่นแรก เนสแก้ Prim start, hover และกรณี Tk/หน้าจอไม่พร้อม พร้อมเพิ่ม regression tests |
| 2026-11-28 | เนส · GUI Redesign / Stabilization | `src/gui.py`, `src/gui_view.py`, `src/gui_layout.py`, `src/gui_raster.py`, `tests/test_gui.py`, `tests/test_gui_layout.py` | [#10](https://github.com/souruuu/CSS113-Graph-Project/pull/10) · [`2a51cc1`](https://github.com/souruuu/CSS113-Graph-Project/commit/2a51cc1ca0f81e0994dd2fc49fa74938965d30ba) · [`f87ea13`](https://github.com/souruuu/CSS113-Graph-Project/commit/f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb) | GUI integration, geometry/raster, lifecycle และ GR-01 |

หลังเนสตรวจ GUI ที่ [commit `f85c7cd`](https://github.com/souruuu/CSS113-Graph-Project/commit/f85c7cdd55bbde7b9fffc79a6d30b010b3af0b21) เพิ่มการแก้ GR-01 ที่ `2a51cc1` เพื่อให้เทสต์รองรับกรณีที่ Tkinter พร้อมใช้งานต่างกันในแต่ละระบบ.

## งานออกแบบ การทดสอบระบบ และเอกสาร

- เนสจัดทำเอกสารตั้งต้น ได้แก่ Technical Design, Test Plan, แผนงาน บันทึกผลงาน และชุดข้อมูลทดสอบ [PR #1](https://github.com/souruuu/CSS113-Graph-Project/pull/1) · [Commit `fbda182`](https://github.com/souruuu/CSS113-Graph-Project/commit/fbda1824a1fd533ce013215e575c32846e6f101e)
- เนสทดสอบการทำงานร่วมกันของส่วนต่าง ๆ และตรวจสอบระบบรอบสุดท้ายโดยใช้ AI ช่วย ผลบน Windows หลัง merge PR #10 ได้แก่ Regression 128/128, Acceptance TC01–TC16 และการทดสอบ CLI/GUI พร้อมบันทึกคำสั่งและผลจริง [Test Results](TEST_RESULTS.md) · [หลักฐานการทดสอบ](TEST_RESULTS.md#post-merge-artifacts)
- เนสจัดทำและแก้ไขเอกสารฉบับส่งมอบ 6 ไฟล์ ฉบับแรกอยู่ใน commit `64c5aa8` ส่วนฉบับแก้ไขรอตรวจใน PR เดิม ซึ่งยังเปิดอยู่ (Open) [Commit `64c5aa8`](https://github.com/souruuu/CSS113-Graph-Project/commit/64c5aa872fc41fd8317683bc133c53795f84a870) · [PR #11](https://github.com/souruuu/CSS113-Graph-Project/pull/11)

ผลที่กล่าวใน PR ของแต่ละฟีเจอร์เป็นรายงานของงานส่วนนั้น GitHub approval ยืนยันการอนุมัติของบัญชีผู้ตรวจ ส่วนผลรันระบบรวมอ้างอิงจากบันทึกการทดสอบของเนส

## ประวัติการตรวจงาน

| PR | รายการตรวจบน GitHub | ขอบเขตหรือข้อยกเว้น |
|---|---|---|
| [#2](https://github.com/souruuu/CSS113-Graph-Project/pull/2) | ไม่พบรายการ review บน GitHub | PR ระบุข้อยกเว้นให้เนสตรวจงานของตนเองและบันทึกการตรวจเบื้องต้น |
| [#5](https://github.com/souruuu/CSS113-Graph-Project/pull/5) | `acacex` (คิว) อนุมัติ | File Loader และ Validation |
| [#6](https://github.com/souruuu/CSS113-Graph-Project/pull/6) | `acacex` (คิว) อนุมัติ | DFS และ BFS |
| [#7](https://github.com/souruuu/CSS113-Graph-Project/pull/7) | `souruuu` (เนส) อนุมัติ | Prim พร้อมข้อสังเกตด้านประสิทธิภาพ |
| [#8](https://github.com/souruuu/CSS113-Graph-Project/pull/8) | `souruuu` (เนส) อนุมัติ | Kruskal, DSU และการตรวจ MST/MSF |
| [#3](https://github.com/souruuu/CSS113-Graph-Project/pull/3) | `RUGUMI` (เบส) และ `souruuu` (เนส) อนุมัติ | Dijkstra |
| [#4](https://github.com/souruuu/CSS113-Graph-Project/pull/4) | `RUGUMI` (เบส) และ `souruuu` (เนส) อนุมัติ | CLI และการตรวจซ้ำหลังแก้ EOF กับการแสดงน้ำหนัก |
| [#9](https://github.com/souruuu/CSS113-Graph-Project/pull/9) | `souruuu` (เนส) อนุมัติ | เนสตรวจหลังแก้ปัญหา GUI และเพิ่มเทสต์ |
| [#10](https://github.com/souruuu/CSS113-Graph-Project/pull/10) | ไม่พบรายการ review บน GitHub | เนสตรวจรับการแสดงผล มีรายงานการตรวจทางเทคนิคและตรวจซ้ำโดยใช้ AI ช่วย |

สำหรับ PR #2 คำอธิบายระบุให้เนสตรวจงานในฐานะเจ้าของงาน และไม่พบการอนุมัติจากสมาชิกคนอื่นบน GitHub ส่วน PR #9 เนสให้ approval หลังรับช่วงแก้ GUI โดยไม่มี human peer review จากสมาชิกคนอื่น สำหรับ PR #10 เนสตรวจรับการแสดงผลและเลือกข้าม human peer review การตรวจทางเทคนิคและการตรวจซ้ำด้วย AI บันทึกไว้ในรายงานการตรวจ PR

## AI Assistance

เนสใช้ **ChatGPT** และ **Codex** ช่วยวางแผน ออกแบบ เขียนและตรวจโค้ด แก้ปัญหา เขียนเทสต์ ทดสอบระบบ และเรียบเรียงเอกสาร ในงาน GUI มีการใช้ Codex ช่วยแก้ปัญหา ปรับการแสดงผล และเพิ่มเทสต์กรณี Tk ไม่พร้อม รายละเอียดการใช้ AI ของเบสและคิวยังรอเจ้าตัวยืนยัน [PR #9](https://github.com/souruuu/CSS113-Graph-Project/pull/9) · [PR #10](https://github.com/souruuu/CSS113-Graph-Project/pull/10)

แหล่งอ้างอิงทางเทคนิคอยู่ใน [README](../README.md#team-and-references)
