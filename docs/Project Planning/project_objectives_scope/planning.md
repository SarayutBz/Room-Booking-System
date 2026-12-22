# 1. Define Project Objectives and Scope

## 1.1 Project Overview

**Project Name:** Room Booking System

**Project Type:** Full-stack Web Application

**Description:**

พัฒนาระบบจองห้องประชุมภายในองค์กร เพื่อให้พนักงานสามารถตรวจสอบห้องประชุมที่ว่าง และจองห้องตามวันและเวลาที่ต้องการได้อย่างสะดวก

ระบบจะมีผู้ใช้งาน 2 บทบาท ได้แก่ Admin และ Employee โดย Admin สามารถจัดการข้อมูลห้องประชุม ส่วน Employee สามารถค้นหาและจัดการรายการจองของตนเองได้

## 1.2 Project Objectives

วัตถุประสงค์ของโปรเจกต์:

1. พัฒนา Full-stack Web Application โดยใช้ React และ Node.js
2. ฝึกพัฒนา Frontend ด้วย React และ TypeScript
3. ฝึกออกแบบและพัฒนา RESTful API ด้วย Express.js
4. เรียนรู้การออกแบบ Relational Database ด้วย PostgreSQL
5. เข้าใจการทำ Authentication และ Role-based Authorization
6. ฝึกจัดการ Business Logic โดยเฉพาะการป้องกันการจองห้องประชุมในช่วงเวลาที่ทับซ้อนกัน
7. ฝึกเขียน Automated Tests และนำระบบไป Deploy

## 1.3 Project Scope (In Scope)

ขอบเขตความสามารถที่ระบบต้องมีใน Version 1 (MVP)

### A. Authentication & Authorization

- User Registration
- User Login / Logout
- Authentication และ Session Management
- Role-based Access Control (Admin / Employee)
- Protected API และ Protected Routes

### B. Room Management

- Admin สามารถสร้างข้อมูลห้องประชุมได้
- Admin สามารถแก้ไขข้อมูลห้องประชุมได้
- Admin สามารถลบหรือปิดใช้งานห้องประชุมได้
- แสดงรายการห้องประชุม
- ค้นหาและกรองห้องประชุม
- กำหนดความจุและรายละเอียดของห้อง

### C. Booking Management

- Employee สามารถดูรายการห้องประชุม
- Employee สามารถจองห้องตามวันและเวลาที่ต้องการ
- Employee สามารถแก้ไขรายการจองของตนเอง
- Employee สามารถยกเลิกการจองของตนเอง
- Employee สามารถดูประวัติการจองของตนเอง
- ระบบต้องตรวจสอบและป้องกันการจองห้องในช่วงเวลาที่ทับซ้อนกัน

## 1.4 Out of Scope (Not Included in V1)

ความสามารถที่ยังไม่รวมอยู่ใน Version 1:

- Email Notification
- Multi-step Booking Approval
- Real-time Chat
- Advanced Analytics Dashboard
- Multi-tenancy (รองรับหลายองค์กร)
- Mobile Application

## 1.5 Target Users

**Admin**

- จัดการข้อมูลห้องประชุม
- ตรวจสอบรายการจองทั้งหมด
- จัดการข้อมูลห้องที่ไม่พร้อมใช้งาน

**Employee**

- ค้นหาและดูรายละเอียดห้องประชุม
- สร้างรายการจอง
- แก้ไขและยกเลิกการจองของตนเอง
- ดูประวัติการจองของตนเอง

## 1.6 Expected Deliverables

เมื่อสิ้นสุดโปรเจกต์ จะต้องได้ผลลัพธ์ดังนี้:

- Frontend Web Application (React + TypeScript)
- Backend REST API (Node.js + Express + TypeScript)
- Relational Database (PostgreSQL)
- Authentication & Authorization
- Room Management System
- Booking Management System
- Automated Tests
- Deployment และ Project Documentation

## 1.7 Project Success Criteria

ถือว่าโปรเจกต์บรรลุเป้าหมายเมื่อ:

1. ผู้ใช้สามารถสมัครสมาชิกและเข้าสู่ระบบได้
2. ระบบสามารถแยกสิทธิ์ Admin และ Employee ได้ถูกต้อง
3. Admin สามารถจัดการข้อมูลห้องประชุมได้
4. Employee สามารถสร้างและจัดการรายการจองของตนเองได้
5. ระบบป้องกันการจองห้องที่มีช่วงเวลาทับซ้อนกันได้ แม้มีคำขอพร้อมกัน
6. API มีการจัดการ Validation และ Error อย่างเหมาะสม
7. ระบบผ่านการทดสอบกรณีการใช้งานหลัก
8. สามารถ Deploy และใช้งานระบบได้จริง
