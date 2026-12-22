# Room Booking System — REST API Specification

| รายการ   | ค่า                                                                                      |
| -------- | --------------------------------------------------------------------------------------- |
| Version  | v1.0 (MVP)                                                                              |
| Base URL | `/api` (dev: `http://localhost:3000/api`)                                               |
| Format   | JSON (`Content-Type: application/json`), UTF-8                                          |
| Auth     | JWT ใน HttpOnly cookie `access_token`                                                   |
| อ้างอิง    | Functional Requirements, ER Diagram, Sequence Diagrams (`room-booking-diagrams.drawio`) |

---

## 1. ข้อตกลงทั่วไป (Conventions)

### 1.1 Authentication

- Login สำเร็จ → server ตั้ง cookie
  `Set-Cookie: access_token=<JWT>; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600`
- Frontend เรียก API ด้วย `credentials: 'include'` — ไม่ต้องแนบ header `Authorization`
- JWT payload: `{ sub: userId, role: "ADMIN" | "EMPLOYEE", iat, exp }`
- Backend ใช้ `userId` และ `role` จาก token เท่านั้น ไม่รับจาก body / query (NFR-SEC-003)

### 1.2 สัญลักษณ์สิทธิ์

| สัญลักษณ์    | ความหมาย                                 |
| --------- | ---------------------------------------- |
| 🌐 Public | ไม่ต้อง login                              |
| 🔒 Auth   | ต้อง login (ทุก role)                      |
| 👑 Admin  | ต้องเป็น ADMIN                             |
| 🙋 Owner  | ต้องเป็นเจ้าของ booking (หรือ Admin ตามที่ระบุ) |

### 1.3 รูปแบบข้อมูล

- `id` ทุกตัวเป็น UUID
- เวลาเป็น ISO 8601 พร้อม timezone เช่น `2026-12-22T09:00:00+07:00` — server เก็บเป็น UTC (`TIMESTAMPTZ`) และส่งกลับเป็น UTC (`...Z`)
- ช่วงเวลาเป็นแบบ `[start, end)` → จอง 09:00–10:00 กับ 10:00–11:00 ไม่ชนกัน
- ชื่อ field เป็น camelCase (DB เป็น snake_case, Prisma map ให้)

### 1.4 Pagination (สำหรับ list)

Query: `page` (default 1), `limit` (default 20, max 100)

```json
{
  "data": [ ... ],
  "meta": { "page": 1, "limit": 20, "total": 42, "totalPages": 3 }
}
```

### 1.5 รูปแบบ Error (ทุก endpoint)

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "ข้อมูลไม่ถูกต้อง",
    "details": [{ "field": "endTime", "message": "endTime must be after startTime" }]
  }
}
```

`details` มีเฉพาะ `VALIDATION_ERROR` · ไม่ส่ง stack trace หรือข้อความจาก DB (NFR-SEC-004)

### 1.6 HTTP Status & Error Codes

| Status | `code`                 | ใช้เมื่อ                                            |
| ------ | ---------------------- | ------------------------------------------------ |
| 200    | —                      | สำเร็จ (GET / PATCH)                              |
| 201    | —                      | สร้างสำเร็จ (POST)                                 |
| 204    | —                      | สำเร็จ ไม่มี body (DELETE, logout)                  |
| 400    | `VALIDATION_ERROR`     | body / query / params ไม่ผ่าน Zod                  |
| 401    | `UNAUTHENTICATED`      | ไม่มี token / token หมดอายุหรือไม่ถูกต้อง               |
| 401    | `INVALID_CREDENTIALS`  | email หรือ password ผิด (ข้อความเดียวกันทั้งสองกรณี)     |
| 403    | `FORBIDDEN`            | role ไม่พอ หรือไม่ใช่เจ้าของ booking                  |
| 404    | `NOT_FOUND`            | ไม่พบ resource                                    |
| 409    | `EMAIL_ALREADY_EXISTS` | สมัครด้วย email ที่มีแล้ว                              |
| 409    | `ROOM_NAME_EXISTS`     | ชื่อห้องซ้ำ                                          |
| 409    | `BOOKING_OVERLAP`      | ช่วงเวลาชนกับการจองอื่น (DB error `23P01`)           |
| 409    | `ROOM_HAS_BOOKINGS`    | ลบห้องที่มีประวัติการจอง                               |
| 422    | `ROOM_INACTIVE`        | จองห้องที่ปิดใช้งาน                                   |
| 422    | `CAPACITY_EXCEEDED`    | attendees > capacity                             |
| 422    | `BOOKING_IN_PAST`      | จอง / แก้เป็นเวลาที่ผ่านมาแล้ว                         |
| 422    | `BOOKING_NOT_EDITABLE` | แก้ / ยกเลิก booking ที่ CANCELLED หรือเริ่มไปแล้ว       |
| 429    | `TOO_MANY_REQUESTS`    | เกิน rate limit (`/auth/login`, `/auth/register`) |
| 500    | `INTERNAL_ERROR`       | ข้อผิดพลาดภายใน                                    |

---

## 2. Endpoint Summary

| #   | Method | Path                      | สิทธิ์      | FR                      |
| --- | ------ | ------------------------- | -------- | ----------------------- |
| A1  | POST   | `/auth/register`          | 🌐       | FR-AUTH-001, 002        |
| A2  | POST   | `/auth/login`             | 🌐       | FR-AUTH-003             |
| A3  | POST   | `/auth/logout`            | 🔒       | FR-AUTH-004             |
| A4  | GET    | `/auth/me`                | 🔒       | FR-AUTH-005             |
| R1  | GET    | `/rooms`                  | 🔒       | FR-ROOM-002, 006        |
| R2  | GET    | `/rooms/:id`              | 🔒       | FR-ROOM-003             |
| R3  | GET    | `/rooms/:id/availability` | 🔒       | FR-BOOK-001 (ตารางเวลา) |
| R4  | POST   | `/rooms`                  | 👑       | FR-ROOM-001             |
| R5  | PATCH  | `/rooms/:id`              | 👑       | FR-ROOM-004             |
| R6  | DELETE | `/rooms/:id`              | 👑       | FR-ROOM-005             |
| B1  | POST   | `/bookings`               | 🔒       | FR-BOOK-001, 002        |
| B2  | GET    | `/bookings/me`            | 🔒       | FR-BOOK-006, 007        |
| B3  | GET    | `/bookings/:id`           | 🙋 / 👑  | FR-BOOK-003             |
| B4  | PATCH  | `/bookings/:id`           | 🙋       | FR-BOOK-004             |
| B5  | POST   | `/bookings/:id/cancel`    | 🙋 / 👑* | FR-BOOK-005             |
| B6  | GET    | `/bookings`               | 👑       | All Bookings (Admin)    |
| S1  | GET    | `/health`                 | 🌐       | ตรวจสถานะระบบ           |

\* Admin ยกเลิกของผู้อื่นได้หรือไม่ — **Open Question** ใน `user-roles-permissions.md` (spec นี้ร่างไว้ว่า "ได้" ดูข้อ 7)

---

## 3. Resource Schemas

### User

```json
{
  "id": "6b1c...-uuid",
  "name": "Somchai Jaidee",
  "email": "somchai@company.com",
  "role": "EMPLOYEE",
  "createdAt": "2026-12-01T03:00:00.000Z"
}
```

ไม่มี `passwordHash` ใน response ใดๆ (NFR-SEC-001)

### Room

```json
{
  "id": "a3f0...-uuid",
  "name": "Meeting Room A",
  "capacity": 8,
  "location": "Floor 3",
  "facilities": ["TV", "Whiteboard"],
  "description": "ห้องประชุมขนาดกลาง",
  "status": "ACTIVE",
  "createdAt": "2026-12-01T03:00:00.000Z",
  "updatedAt": "2026-12-01T03:00:00.000Z"
}
```

### Booking

```json
{
  "id": "c9d2...-uuid",
  "title": "Sprint Planning",
  "attendees": 6,
  "startTime": "2026-12-22T02:00:00.000Z",
  "endTime": "2026-12-22T03:00:00.000Z",
  "status": "CONFIRMED",
  "timeStatus": "UPCOMING",
  "cancelledAt": null,
  "room": { "id": "a3f0...", "name": "Meeting Room A", "location": "Floor 3" },
  "user": { "id": "6b1c...", "name": "Somchai Jaidee" },
  "createdAt": "2026-12-20T08:00:00.000Z",
  "updatedAt": "2026-12-20T08:00:00.000Z"
}
```

`timeStatus` คำนวณตอนตอบกลับ ไม่เก็บใน DB: `UPCOMING` (start > now) · `ONGOING` · `PAST` (end ≤ now)

---

## 4. Auth

### A1. `POST /auth/register` 🌐

Request

```json
{ "name": "Somchai Jaidee", "email": "somchai@company.com", "password": "S3cure!pass" }
```

| Field    | กฎ                                          |
| -------- | ------------------------------------------- |
| name     | string, trim, 2–100 ตัวอักษร                  |
| email    | รูปแบบ email, ≤ 255, แปลงเป็นตัวพิมพ์เล็ก         |
| password | 8–72 ตัวอักษร, มีตัวอักษรและตัวเลขอย่างน้อยอย่างละ 1 |

- Role ถูกกำหนดเป็น `EMPLOYEE` เสมอ (ส่ง `role` มาจะถูก ignore)
- **201** → `{ "user": User }` · ไม่ login อัตโนมัติ (Frontend พาไปหน้า Login)
- Errors: 400 `VALIDATION_ERROR` · 409 `EMAIL_ALREADY_EXISTS` · 429

### A2. `POST /auth/login` 🌐

Request

```json
{ "email": "somchai@company.com", "password": "S3cure!pass" }
```

- **200** → `{ "user": User }` + `Set-Cookie: access_token=...`
- Errors: 400 · 401 `INVALID_CREDENTIALS` ("Invalid email or password") · 429
- Rate limit: 5 ครั้ง / 15 นาที / IP+email

### A3. `POST /auth/logout` 🔒

- **204** + `Set-Cookie: access_token=; Max-Age=0`

### A4. `GET /auth/me` 🔒

- **200** → `{ "user": User }`
- 401 `UNAUTHENTICATED` → Frontend พาไปหน้า Login

---

## 5. Rooms

### R1. `GET /rooms` 🔒

| Query                          | ชนิด                                 | คำอธิบาย                                               |
| ------------------------------ | ----------------------------------- | ----------------------------------------------------- |
| `search`                       | string                              | ค้นใน name / location (ไม่สนตัวพิมพ์)                      |
| `minCapacity`                  | int ≥ 1                             | ความจุขั้นต่ำ                                             |
| `facilities`                   | csv                                 | เช่น `TV,Whiteboard` — ต้องมีครบทุกอย่าง                   |
| `status`                       | `ACTIVE` \| `INACTIVE` \| `ALL`     | Employee เห็นเฉพาะ `ACTIVE` เสมอ · Admin default `ALL` |
| `availableFrom`, `availableTo` | ISO datetime                        | (ต้องส่งคู่กัน) กรองเฉพาะห้องที่ว่างช่วงนี้                       |
| `sort`                         | `name` \| `capacity` \| `-capacity` | default `name`                                        |
| `page`, `limit`                |                                     | ดู 1.4                                                 |

- **200** → `{ data: Room[], meta }`

### R2. `GET /rooms/:id` 🔒

- **200** → `{ "room": Room }`
- 404 (Employee ขอห้อง INACTIVE ก็ได้ 404)

### R3. `GET /rooms/:id/availability?date=2026-12-22` 🔒

ใช้แสดงตารางช่องเวลาในหน้าจอง (`date` ตามเวลาไทย, default วันนี้)

```json
{
  "roomId": "a3f0...",
  "date": "2026-12-22",
  "timezone": "Asia/Bangkok",
  "businessHours": { "start": "08:00", "end": "18:00" },
  "bookings": [
    {
      "id": "c9d2...",
      "startTime": "2026-12-22T02:00:00.000Z",
      "endTime": "2026-12-22T03:00:00.000Z",
      "title": "Sprint Planning",
      "isMine": true
    }
  ]
}
```

- แสดงเฉพาะ `CONFIRMED` · `title` ของคนอื่นแสดงเป็น `"Booked"` (ความเป็นส่วนตัว)
- Frontend คำนวณช่องว่างเอง — ใช้เพื่อ UX เท่านั้น การตัดสินจริงอยู่ที่ B1

### R4. `POST /rooms` 👑

```json
{
  "name": "Meeting Room A",
  "capacity": 8,
  "location": "Floor 3",
  "facilities": ["TV", "Whiteboard"],
  "description": "..."
}
```

| Field       | กฎ                                              |
| ----------- | ----------------------------------------------- |
| name        | required, 1–100, unique (ไม่สนตัวพิมพ์)             |
| capacity    | required, int 1–500                             |
| location    | optional, ≤ 100                                 |
| facilities  | optional, string[] ≤ 20 รายการ, แต่ละรายการ ≤ 50 |
| description | optional, ≤ 1000                                |

- `status` เริ่มต้น `ACTIVE`
- **201** → `{ "room": Room }` · Errors: 400 · 403 · 409 `ROOM_NAME_EXISTS`

### R5. `PATCH /rooms/:id` 👑

- Body: field ใดก็ได้จาก R4 + `status` (`ACTIVE` | `INACTIVE`) — ส่งเฉพาะที่จะแก้
- ลด `capacity` ต่ำกว่า attendees ของการจองในอนาคต → อนุญาต แต่ response มี `warnings: ["3 upcoming bookings exceed new capacity"]`
- ตั้ง `INACTIVE` → การจองในอนาคตยังคงอยู่ (Admin ตัดสินใจยกเลิกเอง)
- **200** → `{ "room": Room, "warnings"?: string[] }` · Errors: 400 · 403 · 404 · 409

### R6. `DELETE /rooms/:id` 👑

- ลบได้เฉพาะห้องที่ไม่เคยมี booking
- **204** · Errors: 403 · 404 · 409 `ROOM_HAS_BOOKINGS` (ให้ใช้ R5 ตั้ง `INACTIVE` แทน)

---

## 6. Bookings

### B1. `POST /bookings` 🔒

```json
{
  "roomId": "a3f0...",
  "title": "Sprint Planning",
  "attendees": 6,
  "startTime": "2026-12-22T09:00:00+07:00",
  "endTime": "2026-12-22T10:00:00+07:00"
}
```

| Field               | กฎ                                                                              |
| ------------------- | ------------------------------------------------------------------------------- |
| roomId              | UUID                                                                            |
| title               | 1–150                                                                           |
| attendees           | int ≥ 1                                                                         |
| startTime / endTime | ISO datetime, นาทีลงตัว 0 หรือ 30                                                  |
| ช่วงเวลา             | `endTime > startTime`, ยาว 30 นาที – 8 ชม., `startTime > now`, ไม่เกิน 90 วันล่วงหน้า |

ลำดับการตรวจ (ตาม Sequence – Create Booking):

1. authenticate → validate body (400)
2. ห้องมีอยู่ (404) · `ACTIVE` (422 `ROOM_INACTIVE`) · `attendees ≤ capacity` (422 `CAPACITY_EXCEEDED`)
3. INSERT ใน transaction → EXCLUDE constraint ชน → 409 `BOOKING_OVERLAP`

- **201** → `{ "booking": Booking }`

409 example

```json
{ "error": { "code": "BOOKING_OVERLAP", "message": "ช่วงเวลานี้ถูกจองแล้ว" } }
```

### B2. `GET /bookings/me` 🔒

| Query           | ค่า                                                                                    |
| --------------- | ------------------------------------------------------------------------------------- |
| `scope`         | `upcoming` (default, end > now, CONFIRMED) · `past` (end ≤ now หรือ CANCELLED) · `all` |
| `status`        | `CONFIRMED` \| `CANCELLED`                                                            |
| `from`, `to`    | ISO date ช่วงวันที่                                                                       |
| `page`, `limit` |                                                                                       |

- เรียง: upcoming → `startTime` ASC · past → `startTime` DESC
- **200** → `{ data: Booking[], meta }`

### B3. `GET /bookings/:id` 🙋 / 👑

- เจ้าของ หรือ Admin เท่านั้น
- **200** → `{ "booking": Booking }` · 403 · 404

### B4. `PATCH /bookings/:id` 🙋

- Body (ส่งเฉพาะที่จะแก้): `title`, `attendees`, `startTime`, `endTime`, `roomId`
- เงื่อนไข: เป็นเจ้าของ · status `CONFIRMED` · ยังไม่ถึง `startTime` เดิม
- ตรวจกฎเดียวกับ B1 (การชนเวลาไม่นับ booking ตัวเอง — constraint จัดการให้เพราะเป็นแถวเดิม)
- **200** → `{ "booking": Booking }` · 400 · 403 · 404 · 409 `BOOKING_OVERLAP` · 422

### B5. `POST /bookings/:id/cancel` 🙋 / 👑*

- ใช้ POST เพราะเป็น action เปลี่ยนสถานะ ไม่ได้ลบข้อมูล (soft cancel เก็บประวัติ)
- ตั้ง `status = CANCELLED`, `cancelledAt = now()` → ช่องเวลาว่างทันที
- เงื่อนไข: status `CONFIRMED` · ยังไม่ถึง `startTime`
- ยกเลิกซ้ำ → 422 `BOOKING_NOT_EDITABLE`
- **200** → `{ "booking": Booking }` · 403 · 404 · 422

### B6. `GET /bookings` 👑

| Query              | ค่า                         |
| ------------------ | -------------------------- |
| `roomId`, `userId` | UUID                       |
| `status`           | `CONFIRMED` \| `CANCELLED` |
| `from`, `to`       | ISO date                   |
| `page`, `limit`    |                            |

- **200** → `{ data: Booking[], meta }` · 403

---

## 7. Authorization Matrix

| Endpoint | EMPLOYEE                | ADMIN                            |
| -------- | ----------------------- | -------------------------------- |
| A1–A4    | ✅                      | ✅                               |
| R1–R3    | ✅ (เห็นเฉพาะห้อง ACTIVE) | ✅ (ทุกห้อง)                       |
| R4–R6    | ❌ 403                  | ✅                               |
| B1, B2   | ✅                      | ✅                               |
| B3       | ของตัวเอง                | ทุกรายการ                         |
| B4       | ของตัวเอง                | ของตัวเอง (ไม่แก้ของคนอื่น)           |
| B5       | ของตัวเอง                | ทุกรายการ ⚠️ รอยืนยัน Open Question |
| B6       | ❌ 403                  | ✅                               |

การเช็กเจ้าของทำที่ Backend: `booking.userId === req.user.id` (AUTHZ-003)

---

## 8. ตัวอย่าง Request ด้วย curl

```bash
# login แล้วเก็บ cookie
curl -i -c cookies.txt -H "Content-Type: application/json" \
  -d '{"email":"somchai@company.com","password":"S3cure!pass"}' \
  http://localhost:3000/api/auth/login

# จองห้อง
curl -b cookies.txt -H "Content-Type: application/json" \
  -d '{"roomId":"<uuid>","title":"Sprint Planning","attendees":6,
       "startTime":"2026-12-22T09:00:00+07:00","endTime":"2026-12-22T10:00:00+07:00"}' \
  http://localhost:3000/api/bookings
```

---

## 9. สิ่งที่ต้องยืนยัน (Open Questions)

1. Admin ยกเลิก / แก้ booking ของคนอื่นได้หรือไม่ (ร่างไว้: ยกเลิกได้, แก้ไม่ได้)
2. เวลาทำการ 08:00–18:00 และ slot 30 นาที — ใช้ค่านี้หรือไม่
3. จองล่วงหน้าได้สูงสุดกี่วัน (ร่างไว้ 90 วัน) และยาวสุดต่อครั้ง (ร่างไว้ 8 ชม.)
4. ให้ Employee เห็นชื่อการประชุมของคนอื่นใน availability หรือไม่ (ร่างไว้: ซ่อนเป็น "Booked")
5. ต้องมี refresh token หรือให้ login ใหม่เมื่อ JWT หมดอายุ (ร่างไว้: login ใหม่, อายุ 1 ชม.)
