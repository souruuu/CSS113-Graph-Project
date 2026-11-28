# CSS113 Graph Project — Test Results

## สภาพแวดล้อมและรุ่นที่ทดสอบ

เนสทดสอบระบบรวมและตรวจสอบระบบรอบสุดท้ายบน Windows โดยใช้ AI ช่วยรันชุดทดสอบ ตรวจผล และจัดเก็บหลักฐาน

| รายการ | หลักฐาน |
|---|---|
| Tested commit | [`f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb`](https://github.com/souruuu/CSS113-Graph-Project/commit/f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb), merge จาก [PR #10](https://github.com/souruuu/CSS113-Graph-Project/pull/10) |
| Verified Git tree | `76f29c1b0bc48f27e6a6dab37ba8d818b5a8afbb` ตรงกับ PR head `2a51cc1ca0f81e0994dd2fc49fa74938965d30ba` |
| Execution | 28 พฤศจิกายน 2569 (2026), Asia/Bangkok |
| Runtime | Windows 11 x64 build 26300, CPython 3.13.12, Tcl/Tk 8.6.12, fresh virtual environment และ native desktop display |
| ที่มาของ source | ตรวจ Git blobs ของไฟล์ทั้งหมดใน archive ของ PR #10 ครบ 40/40 ไฟล์ เมื่อเทียบกับรุ่น GUI ที่เนสตรวจรับ (`f85c7cd`) ตรงกัน 39/40 ไฟล์ โดยต่างเฉพาะ `tests/test_gui.py` |

รันจาก root ของ exact-commit clean copy ผ่าน interpreter ใน venv คำสั่งหลักและ entrypoints ที่ตรวจมีดังนี้

```bash
python -E -s -B -X utf8 -m unittest discover -s tests -v
python -E -s -B -m src.main test_data/sample.txt
python -E -s -B -m src.gui
python -E -s -B -m src.gui test_data/sample.txt
```

Exact argv, environment, exit codes และ timing ของ external probes อยู่ใน `execution-full-regression.json`, `gui-integration-execution.txt`, `interaction-lifecycle.txt` และ process transcripts ใน evidence bundle

### ขอบเขตไฟล์ที่ใช้ตรวจ Git blobs

| รอบตรวจ | ไฟล์ที่เทียบ | ผล |
|---|---|---|
| หลัง merge PR #9 | ไฟล์ทั้ง 34 รายการของรุ่นก่อน GUI (`0e46a4a`) รวมเอกสารและ `.gitignore` เทียบกับ `a6d3f60` | ตรงกัน 34/34 และเพิ่ม `src/gui.py` กับ `tests/test_gui.py` |
| หลัง merge PR #10 | ไฟล์เดิมจาก PR #9 จำนวน 34 รายการ เมื่อไม่นับ `src/gui.py` กับ `tests/test_gui.py` ที่ PR #10 แก้ไข เทียบกับ `f87ea13` | ตรงกัน 34/34 รวมเอกสารและ `.gitignore` เช่นเดียวกับรุ่นก่อน GUI |
| ตรวจเอกสาร 04.1 | ไฟล์ภายใต้ `src/`, `tests/` และ `test_data/` เทียบกับ `f87ea13` | ตรงกัน 34/34 โดยรวม source และ tests ของ GUI รุ่นใหม่ |

## ผลรันหลัง merge PR #10

| ชุดตรวจ | ผล |
|---|---:|
| Core / CLI unit tests | 81/81 |
| GUI Functional / Environment unit tests | 38/38 |
| Geometry / Raster unit tests | 9/9 |
| **Full Regression** | **128/128 · 9.042 s · failures 0 / errors 0 / skips 0** |
| Acceptance TC01–TC16 | 16/16 |
| Direct Acceptance TC01–TC15 | 28/28 subcases |
| Combined Algorithm Integration | 30/30 |
| Independent MST/MSF Oracle | 6/6 fixtures |
| Real CLI | 17/17 scenarios · 135/135 checks |
| GUI Integration | 30/30 algorithm/fixture pairs |
| Interaction / Lifecycle | 18/18 · pending jobs 0 · callback errors 0 |
| Real GUI Entrypoints | 2/2 · exit 0 |
| Targeted Visual Smoke | ตรวจภาพจริง 4 สถานะ ได้แก่ normal, error, compact และ dense |

จำนวน persistent automated tests คือ **128 methods** ซึ่งรวมสามกลุ่มในแถวแรก Acceptance IDs, subcases, scenario checks และ integration เป็นหน่วยนับของการตรวจแต่ละชุด

## Regression รอบ 04.1 Final Technical Documentation

รันบน branch `docs/final-delivery` ที่ source baseline `f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb` วันที่ 28 พฤศจิกายน 2569 เวลา Asia/Bangkok ด้วย Windows 11 x64, CPython 3.13.12 และ Tcl/Tk 8.6.12

```bash
python -E -s -B -X utf8 -m unittest discover -s tests -v
```

ผลรันรอบเอกสาร **128/128 ผ่านใน 10.297 วินาที** โดยมี failure, error และ skip อย่างละ 0 และ exit `0` หลักฐานอยู่ใน `full-regression.txt` และ `readme-sanity.json` ของชุดตรวจเอกสาร 04.1 ผล Post-merge PR #10 ที่ 9.042 วินาทีอยู่ในหัวข้อก่อนหน้า


## Acceptance Matrix

| Test ID | Input | Algorithm / Arguments | Expected | Actual | Result | Evidence |
|---|---|---|---|---|---|---|
| TC01 | `sample.txt` | `dfs(0)` | visit `[0,1,2,4,3]`, tree `[[0,1],[1,2],[2,4],[4,3]]` | visit `[0,1,2,4,3]`, tree `[[0,1],[1,2],[2,4],[4,3]]` | PASS | [A](#post-merge-artifacts) |
| TC02 | `sample.txt` | `bfs(0)` | visit `[0,1,2,3,4]`, tree `[[0,1],[0,2],[1,3],[2,4]]` | visit `[0,1,2,3,4]`, tree `[[0,1],[0,2],[1,3],[2,4]]` | PASS | [A](#post-merge-artifacts) |
| TC03 | `disconnected.txt` | `dfs(0)` | visit `[0,1,2]`, tree `[[0,1],[1,2]]` | visit `[0,1,2]`, tree `[[0,1],[1,2]]` | PASS | [A](#post-merge-artifacts) |
| TC03 | `disconnected.txt` | `bfs(0)` | visit `[0,1,2]`, tree `[[0,1],[1,2]]` | visit `[0,1,2]`, tree `[[0,1],[1,2]]` | PASS | [A](#post-merge-artifacts) |
| TC04 | `invalid_duplicate.txt` | `load_graph(path)` | `ValueError` · `duplicate undirected edge` | `ValueError` · `Duplicate undirected edge (0, 1) in edge record 2.` | PASS | [A](#post-merge-artifacts) |
| TC04 | `invalid_self_loop.txt` | `load_graph(path)` | `ValueError` · `self-loop` | `ValueError` · `Self-loop at vertex 0 in edge record 1.` | PASS | [A](#post-merge-artifacts) |
| TC05 | `sample.txt` | `prim(0)` | `mst`, 1 component(s), 4 edges, weight 8 | `mst`, 1 component(s), 4 edges, weight 8 · components `[[0,1,2,3,4]]` · edges `[[1,2,1],[0,1,2],[3,4,2],[2,4,3]]` | PASS | [A](#post-merge-artifacts) |
| TC06 | `sample.txt` | `kruskal()` | `mst`, 1 component(s), 4 edges, weight 8 | `mst`, 1 component(s), 4 edges, weight 8 · components `[[0,1,2,3,4]]` · edges `[[1,2,1],[0,1,2],[3,4,2],[2,4,3]]` | PASS | [A](#post-merge-artifacts) |
| TC07 | `disconnected.txt` | `prim(0)` | `msf`, 3 component(s), 3 edges, weight 6 · components `[[0,1,2],[3,4],[5]]` | `msf`, 3 component(s), 3 edges, weight 6 · components `[[0,1,2],[3,4],[5]]` · edges `[[1,2,1],[0,1,2],[3,4,3]]` | PASS | [A](#post-merge-artifacts) |
| TC07 | `disconnected.txt` | `kruskal()` | `msf`, 3 component(s), 3 edges, weight 6 · components `[[0,1,2],[3,4],[5]]` | `msf`, 3 component(s), 3 edges, weight 6 · components `[[0,1,2],[3,4],[5]]` · edges `[[1,2,1],[0,1,2],[3,4,3]]` | PASS | [A](#post-merge-artifacts) |
| TC08 | `negative.txt` | `prim(0)` | `mst`, 1 component(s), 3 edges, weight -3 | `mst`, 1 component(s), 3 edges, weight -3 · components `[[0,1,2,3]]` · edges `[[0,1,-4],[2,3,-1],[1,2,2]]` | PASS | [A](#post-merge-artifacts) |
| TC08 | `negative.txt` | `kruskal()` | `mst`, 1 component(s), 3 edges, weight -3 | `mst`, 1 component(s), 3 edges, weight -3 · components `[[0,1,2,3]]` · edges `[[0,1,-4],[2,3,-1],[1,2,2]]` | PASS | [A](#post-merge-artifacts) |
| TC09 | `sample.txt` | `dijkstra(0,4)` | `success`, path `[0,1,2,4]`, weight 6 | `success`, path `[0,1,2,4]`, weight 6 | PASS | [A](#post-merge-artifacts) |
| TC10 | `negative.txt` | `dijkstra(0,3)` | `ValueError` · `Dijkstra cannot process negative edge weights.` | `ValueError` · `Dijkstra cannot process negative edge weights.` | PASS | [A](#post-merge-artifacts) |
| TC11 | `disconnected.txt` | `dijkstra(0,4)` | `unreachable`, path `[]`, weight `None` | `unreachable`, path `[]`, weight `None` | PASS | [A](#post-merge-artifacts) |
| TC12 | `tie.txt` | `prim(0)` | `mst`, 1 component(s), 3 edges, weight 3 | `mst`, 1 component(s), 3 edges, weight 3 · components `[[0,1,2,3]]` · edges `[[0,1,1],[0,2,1],[1,3,1]]` | PASS | [A](#post-merge-artifacts) |
| TC12 | `tie.txt` | `kruskal()` | `mst`, 1 component(s), 3 edges, weight 3 | `mst`, 1 component(s), 3 edges, weight 3 · components `[[0,1,2,3]]` · edges `[[0,1,1],[0,2,1],[1,3,1]]` | PASS | [A](#post-merge-artifacts) |
| TC12 | `tie.txt` | `dijkstra(0,3)` | `success`, path `[0,1,3]`, weight 2 | `success`, path `[0,1,3]`, weight 2 | PASS | [A](#post-merge-artifacts) |
| TC13 | `zero_weight.txt` | `prim(0)` | `mst`, 1 component(s), 2 edges, weight 0 | `mst`, 1 component(s), 2 edges, weight 0 · components `[[0,1,2]]` · edges `[[0,1,0],[1,2,0]]` | PASS | [A](#post-merge-artifacts) |
| TC13 | `zero_weight.txt` | `kruskal()` | `mst`, 1 component(s), 2 edges, weight 0 | `mst`, 1 component(s), 2 edges, weight 0 · components `[[0,1,2]]` · edges `[[0,1,0],[1,2,0]]` | PASS | [A](#post-merge-artifacts) |
| TC13 | `zero_weight.txt` | `dijkstra(0,2)` | `success`, path `[0,1,2]`, weight 0 | `success`, path `[0,1,2]`, weight 0 | PASS | [A](#post-merge-artifacts) |
| TC14 | `single_vertex.txt` | `prim(0)` | `mst`, 1 component(s), 0 edges, weight 0 · components `[[0]]` | `mst`, 1 component(s), 0 edges, weight 0 · components `[[0]]` · edges `[]` | PASS | [A](#post-merge-artifacts) |
| TC14 | `single_vertex.txt` | `kruskal()` | `mst`, 1 component(s), 0 edges, weight 0 · components `[[0]]` | `mst`, 1 component(s), 0 edges, weight 0 · components `[[0]]` · edges `[]` | PASS | [A](#post-merge-artifacts) |
| TC14 | `single_vertex.txt` | `dfs(0)` | visit `[0]`, tree `[]` | visit `[0]`, tree `[]` | PASS | [A](#post-merge-artifacts) |
| TC14 | `single_vertex.txt` | `bfs(0)` | visit `[0]`, tree `[]` | visit `[0]`, tree `[]` | PASS | [A](#post-merge-artifacts) |
| TC14 | `single_vertex.txt` | `dijkstra(0,0)` | `success`, path `[0]`, weight 0 | `success`, path `[0]`, weight 0 | PASS | [A](#post-merge-artifacts) |
| TC15 | `invalid_vertex.txt` | `load_graph(path)` | `ValueError` · `vertex id out of range` | `ValueError` · `Vertex ID out of range in edge record 1.` | PASS | [A](#post-merge-artifacts) |
| TC15 | `invalid_edge_count.txt` | `load_graph(path)` | `ValueError` · `edge count mismatch` | `ValueError` · `edge count mismatch: expected 2 records, found 1.` | PASS | [A](#post-merge-artifacts) |
| TC16 | `sample.txt` | CLI options `1`–`5` และ `0` | รันและแสดงผลทั้งห้าวิธี กลับเมนู โหลดกราฟครั้งเดียวและออกปกติ | DFS/BFS ตรง TC01/02, Dijkstra `0 → 1 → 2 → 4` weight 6, Prim/Kruskal weight 8, exit `0` และ load-once assertion ใน Full Regression ผ่าน | PASS | [B และ C](#post-merge-artifacts) |

รายการ MST/MSF ที่มีคำตอบได้หลายแบบตรวจคุณสมบัติและน้ำหนักขั้นต่ำตาม [Test Plan](TEST_PLAN.md) ส่วน edge lists ใน Actual คือผลที่บันทึกจาก baseline นี้

## Controlled Windows Environment Simulations

| Environment | Passed | Skipped | Total |
|---|---:|---:|---:|
| Supported desktop | 128 | 0 | 128 |
| Missing display | 94 | 34 | 128 |
| Missing `tkinter` | 93 | 35 | 128 |
| Missing `_tkinter` | 93 | 35 | 128 |

ใช้ isolated subprocess จำลอง missing dependency หรือ display ทั้งสาม simulations exit `0` โดย Core/CLI 81 และ Geometry/Raster 9 ผ่านในทุกโหมด GR-01 มี regression tests สำหรับ wrapped import error และ unexpected import/Tcl errors [Environment evidence](#post-merge-artifacts)

## หลักฐานเดิมที่นำมาใช้

- **Algorithm exhaustive** จาก baseline `0e46a4abf01aa92344d8a80f594b067ef80004c4` ได้แก่ Prim 16,384 graph/start pairs และ Kruskal 12,288 calls บนกราฟ 4,096 แบบ ตรวจย้อนกลับได้จาก `algorithm-results.json`, manifest ของ baseline เดิม และ Git blob equivalence ของ Graph, Algorithms, DSU, contracts และ fixtures
- **การตรวจรับ GUI และผลวัดประสิทธิภาพเดิม** อ้างอิง revision `f85c7cdd55bbde7b9fffc79a6d30b010b3af0b21` และหลักฐาน `GUI_OWNER_ACCEPTANCE_RECORD.md`, `owner-accepted-tested-source.zip` กับ `historical/ab-summary.json` ไฟล์ GUI ที่ใช้รันตรงกันทุกไบต์กับ merge tree หลังแก้ GR-01 จึงใช้ผลตรวจรับของเนสและตัวเลข benchmark จากรอบเดิมได้ [PR #10](https://github.com/souruuu/CSS113-Graph-Project/pull/10)

## Reported Pre-merge Linux Verification

รายงานการตรวจ PR #10 ระบุผล **128/128** บน PR head `2a51cc1ca0f81e0994dd2fc49fa74938965d30ba` ด้วย Linux, CPython 3.13.5, Tcl/Tk 8.6.16 และ Xvfb รอบที่เรียก Xvfb โดยตรงจบด้วย exit `0` รายงาน headless ผ่าน 94 และข้าม 34 รายการ ส่วนกรณีขาด GUI modules ผ่าน 93 และข้าม 35 รายการ มี SHA ของรุ่นที่ทดสอบ ส่วนบันทึกผลรัน Linux ฉบับเต็มยังไม่พร้อมให้ตรวจยืนยันอิสระ ข้อความ `Not Run` ใน PR เป็นสถานะก่อนการตรวจ Linux รอบดังกล่าว [PR #10](https://github.com/souruuu/CSS113-Graph-Project/pull/10)

## Pending Verification

การทดสอบบนเครื่องสมาชิกอีกคนยังไม่ได้ดำเนินการ ส่วนการตรวจ Release Candidate และการแตกแล้วทดสอบ Submission ZIP อยู่ในขั้นตอนเตรียมส่ง [เกณฑ์ก่อนส่ง](TEST_PLAN.md#6-verification-before-delivery)

## Post-merge Artifacts

ชุดหลักฐานภายนอก Repository ชื่อ `post-merge-gui-redesign-20261128` มาจากการตรวจระบบรอบสุดท้ายหลัง merge PR #10 ระบุไฟล์ด้วยชื่อในชุดหลักฐานและตรวจ SHA-256 ผ่าน `EVIDENCE_SHA256.txt` รายงานหลักคือ `FINAL_POST_MERGE_SYSTEM_VERIFICATION_REPORT.md` สำหรับ commit `f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb`

| Key | Artifact | ใช้ยืนยัน |
|---|---|---|
| A | `acceptance-results.json` | Expected/actual ราย subcase, combined algorithms และ MST/MSF oracle |
| B | `cli-transcripts.json` | stdin, stdout, stderr, exit และ checks รวม TC16 |
| C | `full-regression.txt`, `geometry-raster-results.txt` | Unit-test IDs, load-once, duration และผลรัน |
| D | `gui-integration-results.json`, `interaction-lifecycle-results.json`, `gui-smoke-results.json` | Result/Canvas evidence, interaction, cleanup และ production entrypoints |
| E | `environment-compatibility-results.json`, `runtime.json`, `execution-full-regression.json` | Environment, command, runtime และ skip/exit details |
| F | `clean-source-provenance.txt`, `tested-source.zip`, `historical-audit.json` | Git tree, raw blob identity และหลักฐานการนำผลเดิมมาใช้ |
| G | `gui-normal.png`, `gui-error.png`, `gui-compact.png`, `gui-dense.png` | ภาพจริงจาก native Windows visual smoke ภาพ normal แสดงใน [README](../README.md#cli-and-gui) |

SHA-256 สำหรับตรวจสำเนา `acceptance-results.json` คือ `c8449839d06344d8b9ec73bf7ab691fccf3bde13953c38da33659f605471f4bf` และ `cli-transcripts.json` คือ `e1b3f5d70738dc9b52ee45a51969d4be32f8cedc03434241d11292e4aa95ef99`
