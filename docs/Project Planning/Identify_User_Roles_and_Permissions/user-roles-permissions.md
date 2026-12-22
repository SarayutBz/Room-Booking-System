# User Roles and Permissions

**Project:** Room Booking System  
**Document:** User Roles and Permissions  
**Version:** 1.0  
**Status:** Draft

---

## 1. Introduction

### 1.1 Purpose

เอกสารฉบับนี้จัดทำขึ้นเพื่อกำหนดบทบาท (User Roles) และสิทธิ์การเข้าถึง (Permissions) ของผู้ใช้งานระบบ Room Booking System

โดยมีวัตถุประสงค์เพื่อกำหนดขอบเขตการเข้าถึงข้อมูลและความสามารถของผู้ใช้งานแต่ละประเภท รวมถึงใช้เป็นแนวทางในการออกแบบและพัฒนาระบบ Authorization ทั้งในฝั่ง Frontend และ Backend

### 1.2 Scope

ระบบกำหนดผู้ใช้งานออกเป็น 2 บทบาท ได้แก่

- Admin
- Employee

### 1.3 Definitions

| Term           | Description                   |
| -------------- | ----------------------------- |
| User           | ผู้ใช้งานที่มีบัญชีในระบบ             |
| Role           | บทบาทของผู้ใช้งาน                |
| Permission     | สิทธิ์ในการเข้าถึงหรือดำเนินการ      |
| Authentication | กระบวนการตรวจสอบตัวตน          |
| Authorization  | กระบวนการตรวจสอบสิทธิ์           |
| Resource       | ข้อมูลหรือทรัพยากรที่ผู้ใช้ต้องการเข้าถึง |

---

## 2. User Roles

### 2.1 Admin

**Description:** ผู้ดูแลระบบ มีหน้าที่จัดการข้อมูลห้องประชุมและดูแลการใช้งานระบบ

**Responsibilities:**

- จัดการข้อมูลห้องประชุม
- ดูรายการจองทั้งหมด
- ตรวจสอบรายละเอียดการจอง
- จัดการรายการจองตามสิทธิ์ที่กำหนด
- เข้าถึงข้อมูลที่จำเป็นสำหรับการดูแลระบบ

### 2.2 Employee

**Description:** พนักงานทั่วไปที่ใช้งานระบบเพื่อค้นหาและจองห้องประชุม

**Responsibilities:**

- ดูรายการห้องประชุม
- ค้นหาและกรองห้องประชุม
- สร้างรายการจองห้องประชุม
- ดูประวัติการจองของตนเอง
- แก้ไขรายการจองของตนเอง
- ยกเลิกรายการจองของตนเอง

---

## 3. Permission Matrix

ตารางแสดงสิทธิ์การเข้าถึงความสามารถของระบบในแต่ละ Role

| Feature                     | Admin | Employee |
| --------------------------- | :---: | :------: |
| View Room List              |   ✓   |    ✓     |
| View Room Details           |   ✓   |    ✓     |
| Create Room                 |   ✓   |    ✗     |
| Update Room                 |   ✓   |    ✗     |
| Delete / Deactivate Room    |   ✓   |    ✗     |
| Search and Filter Rooms     |   ✓   |    ✓     |
| View All Bookings           |   ✓   |    ✗     |
| View Own Bookings           |   ✓   |    ✓     |
| Create Booking              |   ✓   |    ✓     |
| Update Own Booking          |   ✓   |    ✓     |
| Cancel Own Booking          |   ✓   |    ✓     |
| Update Other Users' Booking |   ✓   |    ✗     |
| Cancel Other Users' Booking |   ✓   |    ✗     |

หมายเหตุ: สิทธิ์ของ Admin ในการแก้ไขหรือยกเลิกการจองของผู้อื่นเป็นข้อกำหนดเบื้องต้นที่ต้องยืนยันใน Open Questions

---

## 4. Access Control Rules

### 4.1 Authentication Rules

**AUTHZ-001: Authenticated Access**

- ผู้ใช้ต้องเข้าสู่ระบบก่อนเข้าถึงฟังก์ชันที่ต้องใช้ Authentication
- ระบบต้องตรวจสอบ Session หรือ Token ก่อนอนุญาตให้เข้าถึง Protected Resources
- ผู้ใช้ที่ไม่ได้เข้าสู่ระบบต้องไม่สามารถเรียกใช้งาน Protected API ได้

### 4.2 Role-based Access Control

**AUTHZ-002: Role Verification**

- ระบบต้องตรวจสอบ Role ของผู้ใช้ก่อนอนุญาตให้ดำเนินการที่จำกัดสิทธิ์
- Admin สามารถเข้าถึงฟังก์ชันจัดการห้องประชุม
- Employee ไม่สามารถเข้าถึงฟังก์ชันจัดการห้องประชุม
- การตรวจสอบ Role ต้องดำเนินการที่ Backend

### 4.3 Resource Ownership

**AUTHZ-003: Booking Ownership**

- Employee สามารถดูรายละเอียดรายการจองของตนเองได้
- Employee สามารถแก้ไขรายการจองของตนเองได้
- Employee สามารถยกเลิกรายการจองของตนเองได้
- Employee ไม่สามารถแก้ไขหรือยกเลิกรายการจองของผู้ใช้อื่นได้
- Backend ต้องตรวจสอบความเป็นเจ้าของรายการจองก่อนดำเนินการ

### 4.4 Resource Availability

**AUTHZ-004: Room Availability**

- ผู้ใช้สามารถดูข้อมูลห้องประชุมที่เปิดให้ใช้งานได้
- เฉพาะ Admin เท่านั้นที่สามารถเปลี่ยนสถานะห้องประชุม
- ระบบต้องไม่อนุญาตให้สร้างรายการจองใหม่สำหรับห้องที่ไม่พร้อมใช้งาน

---

## 5. Authorization Enforcement

ระบบต้องตรวจสอบสิทธิ์ทั้งใน Frontend และ Backend โดยแต่ละส่วนมีหน้าที่แตกต่างกัน

### 5.1 Frontend Authorization

Frontend มีหน้าที่ควบคุมการแสดงผลและประสบการณ์ใช้งาน

- แสดงเมนูตาม Role ของผู้ใช้
- ซ่อนปุ่มหรือฟังก์ชันที่ผู้ใช้ไม่มีสิทธิ์
- ป้องกันการเข้าถึงหน้าที่ไม่ได้รับอนุญาตผ่าน Protected Routes
- แสดงหน้า Unauthorized เมื่อผู้ใช้ไม่มีสิทธิ์เข้าถึง

**Important:** Frontend Authorization ไม่สามารถใช้เป็นมาตรการรักษาความปลอดภัยเพียงอย่างเดียวได้

### 5.2 Backend Authorization

Backend เป็นส่วนที่รับผิดชอบการบังคับใช้สิทธิ์จริง

- ตรวจสอบ Authentication ก่อนเข้าถึง Protected API
- ตรวจสอบ Role ก่อนดำเนินการที่จำกัดสิทธิ์
- ตรวจสอบ Ownership ของ Resource
- ปฏิเสธ Request ที่ไม่มีสิทธิ์
- ส่ง HTTP Status Code ที่เหมาะสม เช่น 401 และ 403

---

## 6. Role Assignment and Management

### 6.1 Default Role

- ผู้ใช้ที่สมัครสมาชิกใหม่จะได้รับ Role เป็น Employee โดยอัตโนมัติ
- ผู้ใช้ทั่วไปไม่สามารถกำหนด Role ของตนเองผ่าน Registration Form ได้

### 6.2 Admin Assignment

- การกำหนดบัญชี Admin ต้องดำเนินการผ่านวิธีที่มีการควบคุม เช่น Database Seed หรือการจัดการโดยผู้ดูแลระบบ
- ห้ามให้ผู้สมัครสมาชิกทั่วไปสามารถยกระดับสิทธิ์เป็น Admin ได้ด้วยตนเอง

### 6.3 Role Changes

- การเปลี่ยน Role ต้องดำเนินการโดยผู้มีสิทธิ์ที่เหมาะสม
- การเปลี่ยน Role ต้องมีผลต่อการอนุญาตเข้าถึงทรัพยากรในการ Request ถัดไป

---

## 7. Unauthorized Access Handling

| Scenario                                       | Expected Behavior       |
| ---------------------------------------------- | ----------------------- |
| User is not authenticated                      | Return 401 Unauthorized |
| User has insufficient permissions              | Return 403 Forbidden    |
| User attempts to access another user's booking | Deny access             |
| Employee attempts to manage a room             | Return 403 Forbidden    |
| Invalid or expired authentication              | Reject the request      |

---

## 8. Example Access Scenarios

### Scenario 1: Employee Creates a Booking

**Actor:** Employee

**Action:** Create Booking

**Expected Result:**

- ระบบตรวจสอบ Authentication
- ระบบตรวจสอบ Role
- ระบบตรวจสอบข้อมูลการจอง
- หากผ่านเงื่อนไข ระบบอนุญาตให้สร้างรายการจอง

### Scenario 2: Employee Manages Room

**Actor:** Employee

**Action:** Create / Update / Delete Room

**Expected Result:**

- Backend ตรวจสอบ Role
- ระบบพบว่า Employee ไม่มีสิทธิ์
- ระบบปฏิเสธ Request และส่ง 403 Forbidden

### Scenario 3: Employee Accesses Another User's Booking

**Actor:** Employee

**Action:** Update Booking ที่เป็นของผู้ใช้อื่น

**Expected Result:**

- Backend ตรวจสอบ Authentication
- Backend ตรวจสอบ Ownership
- ระบบปฏิเสธการดำเนินการ

### Scenario 4: Admin Views All Bookings

**Actor:** Admin

**Action:** View All Bookings

**Expected Result:**

- Backend ตรวจสอบ Authentication
- Backend ตรวจสอบ Role
- ระบบอนุญาตให้ดูรายการจองทั้งหมด

---

## 9. Security Considerations

- ห้ามเชื่อถือ Role ที่ส่งมาจาก Client
- ต้องตรวจสอบสิทธิ์ทุกครั้งที่เข้าถึง Protected API
- ต้องป้องกัน IDOR (Insecure Direct Object Reference) โดยตรวจสอบ Ownership ของ Resource
- ต้องไม่เปิดเผยข้อมูลส่วนบุคคลของผู้ใช้อื่นโดยไม่จำเป็น
- ต้องไม่อนุญาตให้ผู้ใช้ทั่วไปแก้ไข Role ของตนเอง
- ต้องจัดการ Session และ Token อย่างเหมาะสม

---

## 10. Open Questions

ประเด็นที่ต้องยืนยันก่อนเริ่มพัฒนา:

1. Admin สามารถแก้ไขและยกเลิกรายการจองของ Employee ได้หรือไม่?
2. Admin สามารถสร้างบัญชี Employee ให้ผู้อื่นได้หรือไม่ หรือใช้เฉพาะ Registration?
3. Admin สามารถดูข้อมูลส่วนบุคคลของผู้จองได้มากน้อยแค่ไหน?
4. เมื่อ Employee ถูกเปลี่ยน Role หรือบัญชีถูกปิดใช้งาน Session เดิมควรถูกยกเลิกทันทีหรือไม่?

---

## 11. Summary

ระบบ Room Booking System ใช้ Role-based Access Control (RBAC) เพื่อควบคุมสิทธิ์การเข้าถึง โดยแบ่งผู้ใช้งานเป็น Admin และ Employee

การตรวจสอบสิทธิ์จะดำเนินการที่ Backend เป็นหลัก ส่วน Frontend ทำหน้าที่ควบคุมการแสดงผลและการนำทาง เพื่อให้ระบบมีความปลอดภัยและป้องกันการเข้าถึงข้อมูลโดยไม่ได้รับอนุญาต
