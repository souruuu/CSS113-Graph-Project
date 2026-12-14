# CSS113 Graph Project — Implementation Status

Graph Core, algorithms, CLI และ GUI merge เข้า `main` แล้ว Technical baseline คือ [`f87ea137`](https://github.com/souruuu/CSS113-Graph-Project/commit/f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb) ดูรายละเอียดผล Post-merge ใน [Test Results](TEST_RESULTS.md)

## Milestones

| Milestone | สถานะ |
|---|---|
| M0 — Baseline | Model, Shared Contracts และ Test Plan ใช้เป็นฐานให้ทีมแยกพัฒนา |
| M1 — Core / CLI | พัฒนาและทดสอบส่วนอ่านไฟล์ อัลกอริทึมทั้งห้า และการแสดงผลผ่าน CLI แล้ว รวมเข้า `main` ครบทุกส่วน |
| M2 — Integration / GUI | Original GUI และ Redesign merge แล้ว ตรวจระบบหลัง PR #10 บน baseline ที่ระบุ |
| M3 — Documentation / Delivery | รวมเอกสารทางเทคนิคและคำอธิบายการใช้ Codex เข้า `main` แล้ว จัดทำรายงาน วิดีโอ และบันทึกการแบ่งงานแล้ว อยู่ระหว่างเตรียมชุดส่งงาน |

## Feature Status

| งาน / PR | ผู้ทำงาน | Implementation | Verification | Review evidence | Merge |
|---|---|---|---|---|---|
| Graph Core [#2](https://github.com/souruuu/CSS113-Graph-Project/pull/2) | เนส | Implemented | Tested on final baseline | เนสตรวจงานของตนเองตามที่ระบุใน PR | Merged [`75e5776`](https://github.com/souruuu/CSS113-Graph-Project/commit/75e57769462829e38f4d5b1f5995833a5004712b) |
| File Loader / Validation [#5](https://github.com/souruuu/CSS113-Graph-Project/pull/5) | เนส | Implemented | Tested on final baseline | คิวอนุมัติ | Merged [`bfe64b4`](https://github.com/souruuu/CSS113-Graph-Project/commit/bfe64b4f75435372d63b5972080de2093627bc17) |
| DFS / BFS [#6](https://github.com/souruuu/CSS113-Graph-Project/pull/6) | เนส | Implemented | Tested on final baseline | คิวอนุมัติ | Merged [`93e69c0`](https://github.com/souruuu/CSS113-Graph-Project/commit/93e69c07b138f2b850643184abf9e2c99f59e245) |
| Prim [#7](https://github.com/souruuu/CSS113-Graph-Project/pull/7) | เบส | Implemented | Tested on final baseline | เนสอนุมัติ | Merged [`123b1d7`](https://github.com/souruuu/CSS113-Graph-Project/commit/123b1d7d8baa13bcdc81859e8b1166f3802b660e) |
| Kruskal / DSU [#8](https://github.com/souruuu/CSS113-Graph-Project/pull/8) | เบส | Implemented | Tested on final baseline | เนสอนุมัติ | Merged [`4b0bb4c`](https://github.com/souruuu/CSS113-Graph-Project/commit/4b0bb4ca164ac0a9bb533d0cb04e09bf6b2b210f) |
| Dijkstra [#3](https://github.com/souruuu/CSS113-Graph-Project/pull/3) | คิว | Implemented | Tested on final baseline | เบสและเนสอนุมัติ | Merged [`3ac65f1`](https://github.com/souruuu/CSS113-Graph-Project/commit/3ac65f1c4e8b0cea9b2a6a65ab28ab0dfde11300) |
| CLI / Display [#4](https://github.com/souruuu/CSS113-Graph-Project/pull/4) | คิว | Implemented | Tested on final baseline | เบสและเนสอนุมัติ | Merged [`0e46a4a`](https://github.com/souruuu/CSS113-Graph-Project/commit/0e46a4abf01aa92344d8a80f594b067ef80004c4) |
| Original GUI [#9](https://github.com/souruuu/CSS113-Graph-Project/pull/9) | คิว (GUI รุ่นแรก), เนส (แก้ปัญหา) | Implemented | Tested on final baseline | เนสอนุมัติหลังแก้ปัญหา | Merged [`a6d3f60`](https://github.com/souruuu/CSS113-Graph-Project/commit/a6d3f606fbc0eef7058fd563191516b91ced2274) |
| GUI Redesign / Stabilization [#10](https://github.com/souruuu/CSS113-Graph-Project/pull/10) | เนส | Implemented | Tested on final baseline | เนสตรวจรับ GUI มีการตรวจทางเทคนิคโดยใช้ AI ช่วย | Merged [`f87ea13`](https://github.com/souruuu/CSS113-Graph-Project/commit/f87ea137c2933f72536d58ea7ec5ad7dc3fa02fb) |

ดูรายละเอียดผลงานของสมาชิก Commit และประวัติการตรวจงานผ่าน GitHub Pull Request ได้ใน [Contribution Log](CONTRIBUTION_LOG.md)

## Pending Delivery

| งาน | สถานะ / เกณฑ์ |
|---|---|
| 04.1 Final Technical Documentation | รวมเอกสาร 6 ไฟล์ผ่าน [PR #11](https://github.com/souruuu/CSS113-Graph-Project/pull/11) (`ecd512e0`) และปรับคำอธิบายการใช้ Codex ผ่าน [PR #12](https://github.com/souruuu/CSS113-Graph-Project/pull/12) (`b76c74ca`) |
| 04.2 Academic Report | จัดทำรายงานแล้ว 10 หน้ารวมปก และภาคผนวก 2 หน้า |
| Contribution Log ฉบับส่งงาน | จัดทำบันทึกการแบ่งงานพร้อมข้อมูลสมาชิกทั้งสามและหลักฐานประกอบแยกไว้ในชุดส่งงาน |
| Independent Member-Machine Verification | ยังไม่มีผลทดสอบจากเครื่องของสมาชิกอีกคน ดูวิธีบันทึกผลใน [Test Plan](TEST_PLAN.md) |
| Release Candidate & Submission ZIP | ขั้นตอนถัดไปคือจัดชุดส่งงาน อัปเดตประวัติ Git และตรวจโปรแกรมหลังแตกไฟล์ `CSS113_Project_<student-id>.zip` ในโฟลเดอร์ใหม่ |
| Presentation Preparation | จัดเตรียมวิดีโอแล้ว การสาธิตตามโจทย์ใช้เวลาประมาณ 15 นาที พร้อมตอบคำถามเกี่ยวกับโปรแกรมและอัลกอริทึม |
| Final Submission | ส่งไฟล์ ZIP หนึ่งชุดต่อกลุ่มผ่าน LEB2 ตามกำหนดการของรายวิชา |
