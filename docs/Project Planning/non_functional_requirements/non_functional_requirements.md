# Non-functional Requirements

**Project:** Room Booking System  
**Document:** Non-functional Requirements  
**Version:** 1.0  
**Status:** Draft

---

## 1. Introduction

### 1.1 Purpose

เอกสารฉบับนี้จัดทำขึ้นเพื่อกำหนด Non-functional Requirements ของระบบ Room Booking System โดยระบุข้อกำหนดด้านคุณภาพ ประสิทธิภาพ ความปลอดภัย ความน่าเชื่อถือ และข้อจำกัดทางเทคนิคที่ระบบต้องรองรับ

ข้อกำหนดเหล่านี้จะใช้เป็นแนวทางในการออกแบบ พัฒนา ทดสอบ และประเมินคุณภาพของระบบ

### 1.2 Scope

Non-functional Requirements ครอบคลุมหัวข้อดังต่อไปนี้:

- Performance
- Security
- Reliability and Availability
- Usability
- Maintainability
- Scalability
- Compatibility
- Data Integrity
- Error Handling and Logging
- Deployment and Environment

---

## 2. Performance Requirements

ข้อกำหนดด้านประสิทธิภาพ เพื่อให้ระบบตอบสนองต่อผู้ใช้งานได้อย่างเหมาะสม

**NFR-PERF-001: API Response Time**

- API ทั่วไปควรตอบสนองภายใน 500 ms สำหรับอย่างน้อย 95% ของ Request ภายใต้โหลดที่กำหนด
- API ที่มีการประมวลผลซับซ้อน เช่น การค้นหารายการจอง ควรตอบสนองภายใน 1,000 ms สำหรับอย่างน้อย 95% ของ Request
- การวัดประสิทธิภาพต้องไม่รวมระยะเวลาการเชื่อมต่อเครือข่ายระหว่าง Client กับ Server ทั้งหมด

**NFR-PERF-002: Frontend Loading Performance**

- หน้าเว็บควรแสดงเนื้อหาหลักได้อย่างรวดเร็ว
- ควรหลีกเลี่ยงการโหลดข้อมูลที่ไม่จำเป็น
- ควรจัดการ Loading State ระหว่างรอข้อมูลจาก Backend

**NFR-PERF-003: Database Query Performance**

- Database Query ควรได้รับการออกแบบให้มีประสิทธิภาพ
- ควรใช้ Index กับคอลัมน์ที่มีการค้นหาและกรองข้อมูลบ่อยตามความเหมาะสม
- หลีกเลี่ยงการดึงข้อมูลจำนวนมากโดยไม่จำเป็น
- ควรใช้ Pagination สำหรับรายการข้อมูลที่มีจำนวนมาก

---

## 3. Security Requirements

ข้อกำหนดด้านความปลอดภัย เพื่อป้องกันการเข้าถึงข้อมูลและการใช้งานระบบโดยไม่ได้รับอนุญาต

**NFR-SEC-001: Password Security**

- รหัสผ่านต้องไม่ถูกจัดเก็บเป็น Plain Text
- ต้องใช้ Password Hashing Algorithm ที่เหมาะสม เช่น Argon2id หรือ bcrypt
- ต้องไม่เปิดเผยรหัสผ่านผ่าน API Response หรือ Log

**NFR-SEC-002: Authentication Security**

- ระบบต้องตรวจสอบ Authentication ก่อนอนุญาตให้เข้าถึง Protected Resources
- ต้องจัดการ Session หรือ Token อย่างปลอดภัย
- หากใช้ Cookie สำหรับ Authentication ต้องกำหนด HttpOnly, Secure และ SameSite ตามความเหมาะสม
- ต้องมีกลไกป้องกันการใช้งาน Session ที่หมดอายุหรือถูกยกเลิกแล้ว

**NFR-SEC-003: Authorization Security**

- Backend ต้องตรวจสอบสิทธิ์การเข้าถึงทุกครั้งที่มีการเรียก API ที่ต้องจำกัดสิทธิ์
- ผู้ใช้ต้องไม่สามารถเข้าถึงหรือแก้ไขข้อมูลของผู้อื่นโดยไม่มีสิทธิ์
- ต้องไม่เชื่อถือ Role หรือ User ID ที่ส่งมาจาก Frontend โดยไม่ตรวจสอบ

**NFR-SEC-004: Input Validation**

- ต้องตรวจสอบและ Validate ข้อมูลที่รับเข้ามาจาก Client
- ต้องป้องกัน SQL Injection และการโจมตีผ่านข้อมูล Input
- ต้องใช้ Parameterized Queries หรือ ORM ที่จัดการ Query อย่างปลอดภัย
- ต้องไม่เปิดเผยข้อมูลภายในระบบผ่าน Error Response

**NFR-SEC-005: Sensitive Information Protection**

- ข้อมูลสำคัญ เช่น Database Credentials และ Secret Keys ต้องจัดเก็บใน Environment Variables หรือ Secret Management
- ต้องไม่ Commit ไฟล์ที่มีข้อมูลลับลง Git Repository
- ระบบต้องใช้งาน HTTPS ใน Production Environment

---

## 4. Reliability and Availability Requirements

ข้อกำหนดด้านความน่าเชื่อถือและความพร้อมใช้งานของระบบ

**NFR-REL-001: System Reliability**

- ระบบต้องสามารถทำงานได้อย่างถูกต้องตาม Business Rules
- เมื่อเกิดข้อผิดพลาด ระบบต้องไม่บันทึกข้อมูลที่ไม่สมบูรณ์
- การดำเนินการที่เกี่ยวข้องกับข้อมูลหลายรายการต้องมีการจัดการ Transaction อย่างเหมาะสม

**NFR-REL-002: Concurrent Request Handling**

- ระบบต้องรองรับการเรียกใช้งาน API พร้อมกันจากผู้ใช้หลายคน
- การจองห้องต้องป้องกัน Race Condition
- ต้องรับประกันว่าไม่มีรายการจองที่มีช่วงเวลาทับซ้อนกันสำหรับห้องเดียวกัน
- การตรวจสอบและบันทึกการจองต้องมีการควบคุมความสอดคล้องของข้อมูลในระดับ Database

**NFR-REL-003: Failure Handling**

- หาก Backend หรือ Database เกิดข้อผิดพลาด ระบบต้องสามารถแจ้งผลลัพธ์ที่เหมาะสมให้ผู้ใช้ทราบ
- ระบบต้องไม่แสดงข้อมูล Error ภายในที่อาจกระทบต่อความปลอดภัย
- ระบบต้องไม่บันทึกข้อมูลซ้ำจากการจัดการ Request ที่ผิดพลาด

**NFR-REL-004: Data Backup**

- ควรมีแนวทางสำรองข้อมูล Database
- ต้องสามารถกู้คืนข้อมูลจาก Backup ได้
- ต้องมีการทดสอบกระบวนการ Restore ข้อมูล

---

## 5. Usability Requirements

ข้อกำหนดด้านประสบการณ์และความสะดวกในการใช้งาน

**NFR-USE-001: Responsive Design**

- ระบบต้องรองรับ Desktop, Tablet และ Mobile
- Layout ต้องปรับเปลี่ยนตามขนาดหน้าจอ
- ผู้ใช้ต้องสามารถใช้งานฟังก์ชันหลักได้บนอุปกรณ์ที่รองรับ

**NFR-USE-002: User Feedback**

- ระบบต้องแสดง Loading State ระหว่างประมวลผล
- ระบบต้องแจ้งผลสำเร็จหรือข้อผิดพลาดให้ผู้ใช้ทราบ
- ข้อความแจ้งเตือนต้องเข้าใจง่ายและสื่อความหมายชัดเจน

**NFR-USE-003: Navigation**

- เมนูและโครงสร้างการนำทางต้องเข้าใจง่าย
- ผู้ใช้ต้องสามารถเข้าถึงฟังก์ชันหลักได้โดยไม่ซับซ้อน
- หน้าจอต้องแสดงเฉพาะเมนูที่เกี่ยวข้องกับสิทธิ์ของผู้ใช้

**NFR-USE-004: Form Usability**

- Form ต้องมีการระบุข้อมูลที่จำเป็นอย่างชัดเจน
- ต้องแสดง Validation Message ในตำแหน่งที่เหมาะสม
- ต้องไม่ล้างข้อมูลที่ผู้ใช้กรอกไปแล้วโดยไม่จำเป็นเมื่อเกิดข้อผิดพลาด

---

## 6. Maintainability Requirements

ข้อกำหนดด้านการบำรุงรักษาและพัฒนาระบบในอนาคต

**NFR-MAIN-001: Code Structure**

- Frontend และ Backend ต้องแยกความรับผิดชอบอย่างชัดเจน
- โค้ดต้องแบ่งตามหน้าที่และขอบเขตของ Module
- หลีกเลี่ยงการเขียน Business Logic รวมไว้ใน Component หรือ Controller โดยไม่จำเป็น

**NFR-MAIN-002: Code Quality**

- ต้องใช้ TypeScript สำหรับ Frontend และ Backend
- ต้องกำหนด Type ให้กับข้อมูลและ Function อย่างเหมาะสม
- ต้องใช้ ESLint และ Prettier เพื่อรักษามาตรฐานของโค้ด
- ต้องหลีกเลี่ยงการเขียนโค้ดซ้ำโดยไม่จำเป็น

**NFR-MAIN-003: Documentation**

- ต้องมี README สำหรับอธิบายโปรเจกต์และวิธีติดตั้ง
- ต้องมีเอกสารอธิบาย Architecture, Database และ API
- ต้องมีคำอธิบาย Environment Variables ที่จำเป็น

**NFR-MAIN-004: Testability**

- ระบบต้องสามารถทดสอบ Unit และ Integration ได้
- Business Logic สำคัญต้องสามารถทดสอบแยกจากส่วนอื่นได้
- ต้องมี Automated Tests สำหรับฟังก์ชันสำคัญ เช่น Authentication และ Booking

---

## 7. Scalability Requirements

ข้อกำหนดด้านความสามารถในการรองรับการเติบโตของระบบ

**NFR-SCALE-001: User Scalability**

- โครงสร้างระบบควรรองรับการเพิ่มจำนวนผู้ใช้งานในอนาคต
- Backend ต้องรองรับ Concurrent Requests ได้อย่างเหมาะสม
- ไม่ควรออกแบบระบบโดยผูกการทำงานไว้กับผู้ใช้เพียงคนเดียว

**NFR-SCALE-002: Data Scalability**

- ระบบต้องสามารถรองรับจำนวนห้องและรายการจองที่เพิ่มขึ้นได้
- ต้องใช้ Pagination และ Database Index ตามความเหมาะสม
- การค้นหาและเรียกดูข้อมูลต้องไม่จำเป็นต้องโหลดข้อมูลทั้งหมดในครั้งเดียว

---

## 8. Compatibility Requirements

ข้อกำหนดด้านความเข้ากันได้กับอุปกรณ์และซอฟต์แวร์

**NFR-COMP-001: Browser Compatibility**

- ระบบต้องรองรับ Browser สมัยใหม่ เช่น Google Chrome, Microsoft Edge และ Mozilla Firefox
- ต้องทดสอบการทำงานบน Browser ที่กำหนด
- ต้องไม่ใช้ API หรือ Feature ที่ไม่รองรับโดย Browser เป้าหมายโดยไม่มีการจัดการรองรับ

**NFR-COMP-002: Operating System Compatibility**

- ระบบต้องสามารถใช้งานผ่าน Web Browser บน Windows และ macOS
- ไม่จำเป็นต้องติดตั้งโปรแกรมเพิ่มเติมบนเครื่องผู้ใช้งาน

---

## 9. Data Integrity Requirements

ข้อกำหนดด้านความถูกต้องและความสอดคล้องของข้อมูล

**NFR-DATA-001: Data Consistency**

- ข้อมูลที่บันทึกต้องมีความถูกต้องและสอดคล้องกับ Business Rules
- ต้องใช้ Database Constraints ตามความเหมาะสม
- ต้องป้องกันการบันทึกข้อมูลที่ไม่สัมพันธ์กัน

**NFR-DATA-002: Transaction Management**

- การดำเนินการที่ต้องเปลี่ยนแปลงข้อมูลหลายส่วนต้องใช้ Database Transaction ตามความเหมาะสม
- หากเกิดข้อผิดพลาดระหว่าง Transaction ต้องสามารถ Rollback ได้
- ต้องไม่เกิดข้อมูลบางส่วนถูกบันทึกเมื่อการดำเนินการไม่สำเร็จ

**NFR-DATA-003: Historical Data Preservation**

- ข้อมูลประวัติการจองต้องไม่สูญหายโดยไม่จำเป็น
- การยกเลิกการจองต้องไม่ทำลายข้อมูลประวัติที่เกี่ยวข้อง
- การจัดการข้อมูลห้องต้องไม่ทำให้ข้อมูลการจองย้อนหลังสูญหาย

---

## 10. Error Handling and Logging Requirements

ข้อกำหนดด้านการจัดการข้อผิดพลาดและบันทึกเหตุการณ์

**NFR-LOG-001: Centralized Error Handling**

- Backend ต้องมีแนวทางจัดการ Error ที่เป็นมาตรฐาน
- API ต้องส่ง HTTP Status Code ให้สอดคล้องกับประเภทของข้อผิดพลาด
- Error Response ต้องมีรูปแบบที่สม่ำเสมอ

**NFR-LOG-002: Application Logging**

- ระบบต้องบันทึก Error ที่เกิดขึ้นระหว่างการทำงาน
- Log ควรมีข้อมูลที่ช่วยวิเคราะห์ปัญหา เช่น Timestamp และ Error Context
- ต้องไม่บันทึก Password, Token หรือ Sensitive Information ลง Log

**NFR-LOG-003: Debugging Support**

- ระบบควรมีข้อมูลที่ช่วยให้ Developer วิเคราะห์และแก้ไขปัญหาได้
- ควรแยก Log ระหว่าง Development และ Production Environment

---

## 11. Deployment and Environment Requirements

ข้อกำหนดด้านการติดตั้งและสภาพแวดล้อมการทำงาน

**NFR-DEP-001: Environment Separation**

- ต้องแยก Environment สำหรับ Development และ Production
- แต่ละ Environment ต้องสามารถกำหนด Configuration แยกจากกันได้
- ห้ามนำ Credentials ของ Production มาใช้ใน Development โดยไม่จำเป็น

**NFR-DEP-002: Deployment**

- Frontend และ Backend ต้องสามารถ Deploy ได้
- ต้องมีขั้นตอนการติดตั้งและเริ่มต้นระบบที่ชัดเจน
- ต้องสามารถกำหนด Environment Variables สำหรับ Production ได้

**NFR-DEP-003: Reproducible Development Environment**

- ต้องมีขั้นตอน Setup Environment ที่ Developer คนอื่นสามารถทำตามได้
- ต้องมีการกำหนด Dependencies และ Version ที่จำเป็น
- ควรใช้ Docker Compose สำหรับจัดการ Development Services เช่น PostgreSQL

---

## 12. Non-functional Requirements Summary

| Category        | Requirement IDs      |
| --------------- | -------------------- |
| Performance     | NFR-PERF-001 to 003  |
| Security        | NFR-SEC-001 to 005   |
| Reliability     | NFR-REL-001 to 004   |
| Usability       | NFR-USE-001 to 004   |
| Maintainability | NFR-MAIN-001 to 004  |
| Scalability     | NFR-SCALE-001 to 002 |
| Compatibility   | NFR-COMP-001 to 002  |
| Data Integrity  | NFR-DATA-001 to 003  |
| Logging         | NFR-LOG-001 to 003   |
| Deployment      | NFR-DEP-001 to 003   |

---

## 13. Open Questions

ประเด็นที่ต้องพิจารณาเพิ่มเติมก่อนเริ่มพัฒนา:

- ระบบต้องรองรับผู้ใช้งานพร้อมกันจำนวนเท่าใด?
- ควรกำหนดเป้าหมาย API Response Time ที่เท่าใด?
- ต้องสำรองข้อมูล Database บ่อยแค่ไหน?
- ต้องเก็บ Log ย้อนหลังเป็นระยะเวลานานเท่าใด?
- Browser เวอร์ชันขั้นต่ำที่ต้องรองรับคืออะไร?
- ต้องกำหนดเป้าหมาย Availability ของระบบหรือไม่?
