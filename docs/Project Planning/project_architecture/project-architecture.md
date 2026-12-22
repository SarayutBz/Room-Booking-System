# Room Booking System — Project Architecture

เอกสารนี้กำหนด **โครงสร้างโค้ด เลเยอร์ และข้อตกลงในการพัฒนา** ให้ตรงกับ
System Architecture, ER Diagram, Sequence Diagrams (`room-booking-diagrams.drawio`) และ `api_spec/api-specification.md`

---

## 1. ภาพรวม

| หัวข้อ               | การตัดสินใจ                          | เหตุผล                                                                                                |
| ------------------ | ---------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Repo               | **Monorepo** (pnpm workspaces)     | แชร์ type / Zod schema ระหว่าง web กับ api ได้ทันที, PR เดียวแก้ได้ทั้งสองฝั่ง                                    |
| Frontend           | React 18 + TypeScript + Vite (SPA) | ตาม planning.md                                                                                      |
| Backend            | Node.js 20 + Express + TypeScript  | ตาม planning.md                                                                                      |
| ORM / DB           | Prisma + PostgreSQL 16             | type-safe query, migration, รองรับ EXCLUDE ผ่าน raw SQL                                                |
| Validation         | Zod (ใน `packages/shared`)         | schema เดียวใช้ทั้ง form และ API                                                                         |
| Architecture style | **Feature-based + Layered**        | แต่ละ feature (auth / rooms / bookings) แยกโฟลเดอร์ ภายในแบ่ง route → controller → service → repository |
| Package manager    | pnpm 9                             | workspace เร็ว, lockfile เดียว                                                                         |

```
Browser ──► apps/web (React) ──HTTP/JSON + cookie──► apps/api (Express) ──Prisma──► PostgreSQL
                 ▲                                         ▲
                 └────────── packages/shared (Zod schemas, types, constants) ──┘
```

---

## 2. โครงสร้างโฟลเดอร์

```
room-booking-system/
├─ apps/
│  ├─ web/                      # Frontend
│  └─ api/                      # Backend
├─ packages/
│  └─ shared/                   # Zod schemas + types + constants ที่ใช้ร่วม
├─ docs/                        # เอกสารโปรเจกต์ (Project Planning, diagrams, API spec)
├─ e2e/                         # Playwright tests
├─ .github/workflows/ci.yml
├─ docker-compose.yml           # PostgreSQL (dev + test)
├─ .env.example
├─ package.json                 # scripts รวม (dev, build, test, lint)
├─ pnpm-workspace.yaml
├─ tsconfig.base.json
└─ README.md                    # วิธี setup (NFR-DEP-003)
```

### 2.1 `packages/shared`

```
packages/shared/src/
├─ schemas/
│  ├─ auth.schema.ts        # registerSchema, loginSchema
│  ├─ room.schema.ts        # createRoomSchema, updateRoomSchema, roomQuerySchema
│  └─ booking.schema.ts     # createBookingSchema (refine: end > start, slot 30 นาที)
├─ types/
│  ├─ api.ts                # ApiError, Paginated<T>
│  └─ entities.ts           # User, Room, Booking (รูปแบบ response)
├─ constants/
│  ├─ error-codes.ts        # 'BOOKING_OVERLAP' | 'CAPACITY_EXCEEDED' | ...
│  └─ booking-rules.ts      # SLOT_MINUTES=30, MAX_DURATION_HOURS=8, MAX_ADVANCE_DAYS=90
└─ index.ts
```

กฎ: **ห้าม import อะไรจาก web หรือ api** และห้ามมีโค้ดที่ผูกกับ Node หรือ DOM

### 2.2 `apps/api`

```
apps/api/
├─ prisma/
│  ├─ schema.prisma
│  ├─ migrations/           # รวม migration raw SQL: btree_gist + EXCLUDE constraint
│  └─ seed.ts               # admin 1 คน, employee 2 คน, ห้อง 5 ห้อง
├─ src/
│  ├─ app.ts                # สร้าง express app (ไม่ listen) → ใช้ใน test ได้
│  ├─ server.ts             # listen + graceful shutdown
│  ├─ config/
│  │  └─ env.ts             # อ่าน + validate env ด้วย Zod (fail fast ถ้าขาด)
│  ├─ lib/
│  │  ├─ prisma.ts          # PrismaClient singleton
│  │  ├─ jwt.ts             # sign / verify
│  │  ├─ password.ts        # hash / compare (bcrypt)
│  │  └─ logger.ts          # pino (ไม่ log password / token)
│  ├─ middlewares/
│  │  ├─ authenticate.ts    # cookie → req.user
│  │  ├─ authorize.ts       # authorize('ADMIN')
│  │  ├─ validate.ts        # validate({ body, query, params })
│  │  ├─ rate-limit.ts
│  │  └─ error-handler.ts   # AppError / ZodError / Prisma error → JSON ตาม API spec
│  ├─ errors/
│  │  └─ app-error.ts       # AppError(status, code, message) + subclasses
│  ├─ modules/
│  │  ├─ auth/
│  │  │  ├─ auth.routes.ts
│  │  │  ├─ auth.controller.ts
│  │  │  ├─ auth.service.ts
│  │  │  └─ auth.service.test.ts
│  │  ├─ rooms/
│  │  │  ├─ rooms.routes.ts
│  │  │  ├─ rooms.controller.ts
│  │  │  ├─ rooms.service.ts
│  │  │  ├─ rooms.repository.ts
│  │  │  └─ rooms.mapper.ts         # Prisma model → Room response
│  │  └─ bookings/
│  │     ├─ bookings.routes.ts
│  │     ├─ bookings.controller.ts
│  │     ├─ bookings.service.ts     # กฎธุรกิจ + แปลง 23P01 → BOOKING_OVERLAP
│  │     ├─ bookings.repository.ts
│  │     ├─ bookings.policy.ts      # canView / canEdit / canCancel (AUTHZ-003)
│  │     └─ bookings.mapper.ts      # + timeStatus
│  └─ routes.ts             # รวม router ทั้งหมดใต้ /api
└─ tests/
   ├─ helpers/              # สร้าง user/room, login แล้วได้ cookie, reset DB
   └─ integration/          # Supertest: auth.test.ts, rooms.test.ts, bookings.test.ts
```

### 2.3 `apps/web`

```
apps/web/src/
├─ main.tsx
├─ app/
│  ├─ App.tsx
│  ├─ router.tsx            # เส้นทางทั้งหมด
│  ├─ providers.tsx         # QueryClientProvider, AuthProvider, Toaster
│  └─ guards/
│     ├─ ProtectedRoute.tsx # ต้อง login
│     └─ RoleRoute.tsx      # ต้องเป็น ADMIN
├─ lib/
│  ├─ api-client.ts         # fetch wrapper: credentials 'include', แปลง error → ApiError
│  ├─ query-client.ts       # 401 ที่ไหนก็ได้ → ล้าง cache + ไป /login
│  └─ date.ts               # แปลง UTC ↔ Asia/Bangkok, format
├─ components/              # UI กลาง ไม่รู้จัก feature
│  ├─ ui/                   # Button, Input, Select, Modal, Badge, Card, Spinner, EmptyState
│  └─ layout/               # AppLayout, Navbar, MobileNav
├─ features/
│  ├─ auth/
│  │  ├─ api.ts             # login(), register(), logout(), me()
│  │  ├─ hooks.ts           # useMe, useLogin, useLogout
│  │  ├─ pages/             # LoginPage, RegisterPage
│  │  └─ components/
│  ├─ rooms/
│  │  ├─ api.ts
│  │  ├─ hooks.ts           # useRooms(filters), useRoom(id), useAvailability(id, date)
│  │  ├─ pages/             # RoomsPage, RoomDetailPage, ManageRoomsPage, RoomFormPage
│  │  └─ components/        # RoomCard, RoomFilters, TimeSlotGrid
│  └─ bookings/
│     ├─ api.ts
│     ├─ hooks.ts           # useCreateBooking (invalidate rooms availability + my bookings)
│     ├─ pages/             # BookingPage, MyBookingsPage, AllBookingsPage
│     └─ components/        # BookingForm, BookingSummary, BookingCard, CancelDialog
└─ test/                    # setup สำหรับ Vitest + Testing Library
```

### 2.4 Routes ฝั่ง Frontend (ตามหน้าใน Figma)

| Path                                        | หน้า                  | Guard       |
| ------------------------------------------- | -------------------- | ----------- |
| `/login`                                    | 01 Login             | guest only  |
| `/register`                                 | Register             | guest only  |
| `/rooms`                                    | 02 Rooms             | 🔒          |
| `/rooms/:id`                                | 03 Room Detail + จอง | 🔒          |
| `/bookings`                                 | 04 My Bookings       | 🔒          |
| `/bookings/:id/edit`                        | 05 Edit Booking      | 🔒 (เจ้าของ) |
| `/admin/rooms`                              | 06 Manage Rooms      | 👑          |
| `/admin/rooms/new`, `/admin/rooms/:id/edit` | 07 Room Form         | 👑          |
| `/admin/bookings`                           | 08 All Bookings      | 👑          |
| `*`                                         | Not Found            | —           |

---

## 3. กฎของเลเยอร์ (Backend)

```
routes ─► middlewares ─► controller ─► service ─► repository ─► Prisma ─► DB
                                          │
                                          └─► policy (สิทธิ์ระดับข้อมูล)
```

| เลเยอร์         | ทำ                                                       | ห้ามทำ                       |
| -------------- | -------------------------------------------------------- | --------------------------- |
| **routes**     | ผูก path + middleware (authenticate, authorize, validate) | มี logic                     |
| **controller** | อ่าน `req` → เรียก service → ส่ง response + status          | เรียก Prisma ตรง, มีกฎธุรกิจ    |
| **service**    | กฎธุรกิจ, transaction, throw `AppError`                    | รู้จัก `req`/`res` ของ Express |
| **policy**     | ตอบว่า user ทำ action นี้กับ resource นี้ได้ไหม                 | query DB เอง                |
| **repository** | query ผ่าน Prisma, คืน Prisma model                        | ตัดสินใจทางธุรกิจ               |
| **mapper**     | แปลง model → response (ตัด passwordHash, เพิ่ม timeStatus)  | —                           |

ทิศทาง dependency ไปทางขวาเท่านั้น — service ทดสอบได้โดยไม่ต้องเปิด HTTP

### ตัวอย่างการไหลของ `POST /api/bookings`

```ts
// bookings.routes.ts
router.post('/', authenticate, validate({ body: createBookingSchema }), controller.create);

// bookings.controller.ts
export const create: RequestHandler = async (req, res) => {
  const booking = await bookingsService.create(req.user.id, req.body);
  res.status(201).json({ booking: toBookingResponse(booking, req.user) });
};

// bookings.service.ts
export async function create(userId: string, input: CreateBookingInput) {
  const room = await roomsRepo.findById(input.roomId);
  if (!room) throw new NotFoundError('Room not found');
  if (room.status !== 'ACTIVE') throw new UnprocessableError('ROOM_INACTIVE');
  if (input.attendees > room.capacity) throw new UnprocessableError('CAPACITY_EXCEEDED');
  try {
    return await bookingsRepo.create({ ...input, userId });
  } catch (e) {
    if (isExclusionViolation(e)) throw new ConflictError('BOOKING_OVERLAP'); // 23P01
    throw e;
  }
}
```

Express 5 ส่ง error จาก async handler ไป `error-handler` ให้อัตโนมัติ (ไม่ต้องใช้ try/catch ทุก controller)

---

## 4. กฎฝั่ง Frontend

| เรื่อง         | ข้อตกลง                                                                                                            |
| ------------ | ----------------------------------------------------------------------------------------------------------------- |
| Server state | TanStack Query เท่านั้น — ไม่เก็บข้อมูลจาก API ใน useState/Context                                                       |
| Client state | useState ในคอมโพเนนต์; Context เฉพาะ auth user                                                                     |
| Forms        | React Hook Form + `zodResolver(schema จาก shared)`                                                                |
| Query keys   | `['rooms', filters]`, `['rooms', id]`, `['rooms', id, 'availability', date]`, `['bookings', 'me', scope]`         |
| Mutation     | หลังสำเร็จ invalidate key ที่เกี่ยวข้อง; 409 `BOOKING_OVERLAP` → toast + refetch availability                            |
| Import       | feature import จาก `components/` และ `lib/` ได้ แต่ **ห้าม import ข้าม feature** (ใช้ผ่าน shared/ หรือย้ายขึ้น components/) |
| Styling      | Tailwind CSS + token สี/ระยะตาม Figma                                                                              |
| สถานะหน้า     | ทุกหน้าที่โหลดข้อมูลต้องมี loading / error / empty (FR-SYS-001)                                                           |

---

## 5. Database & Migrations

- `schema.prisma` เป็น source of truth ของตาราง, enum, index
- สิ่งที่ Prisma เขียนไม่ได้ → แก้ไฟล์ `migration.sql` ด้วยมือในขั้นตอน `prisma migrate dev --create-only`:
  ```sql
  CREATE EXTENSION IF NOT EXISTS btree_gist;
  ALTER TABLE bookings ADD CONSTRAINT bookings_no_overlap
    EXCLUDE USING gist (room_id WITH =, tstzrange(start_time, end_time, '[)') WITH &&)
    WHERE (status = 'CONFIRMED');
  ALTER TABLE bookings ADD CONSTRAINT bookings_time_check CHECK (end_time > start_time);
  ```
- ห้ามแก้ migration ที่ merge แล้ว — สร้างตัวใหม่เสมอ
- Test ใช้ DB แยก (`room_booking_test`) และ `prisma migrate reset --force` ก่อนรัน suite

---

## 6. Configuration & Environment

`.env.example` (commit ได้ · `.env` ห้าม commit — NFR-SEC-005)

```dotenv
# api
NODE_ENV=development
PORT=3000
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/room_booking
JWT_SECRET=change-me-at-least-32-characters
JWT_EXPIRES_IN=1h
CORS_ORIGIN=http://localhost:5173
COOKIE_SECURE=false

# web
VITE_API_URL=http://localhost:3000/api
```

`config/env.ts` validate ด้วย Zod — ถ้าขาดหรือผิดรูปแบบ server ไม่ start

---

## 7. Coding Conventions

| เรื่อง          | ข้อตกลง                                                                             |
| ------------- | ---------------------------------------------------------------------------------- |
| ภาษา          | TypeScript `strict: true` ทุก package, ห้าม `any` (ESLint error)                     |
| ชื่อไฟล์         | backend `kebab.case.ts` (`bookings.service.ts`) · React component `PascalCase.tsx` |
| ชื่อ            | ตัวแปร/ฟังก์ชัน camelCase · type/component PascalCase · ค่าคงที่ UPPER_SNAKE              |
| Lint / Format | ESLint (typescript-eslint, react-hooks, import/no-cycle) + Prettier                |
| Pre-commit    | Husky + lint-staged (lint + format ไฟล์ที่แก้)                                         |
| Commit        | Conventional Commits: `feat(bookings): ...`, `fix(auth): ...`                      |
| Branch        | `main` (protected) ← `feat/<scope>-<desc>`, `fix/...` ผ่าน PR + CI เขียว             |
| Path alias    | `@/` = `src/` ในแต่ละ app · `@room-booking/shared` สำหรับ shared                     |

---

## 8. Testing Strategy

| ระดับ              | เครื่องมือ                           | อยู่ที่                          | ครอบคลุม                                                                                     |
| ----------------- | --------------------------------- | ---------------------------- | ------------------------------------------------------------------------------------------- |
| Unit              | Vitest                            | ข้างไฟล์ `*.test.ts`           | service, policy, mapper, Zod schema, util เวลา                                              |
| Integration (API) | Vitest + Supertest + Postgres จริง | `apps/api/tests/integration` | ทุก endpoint: สิทธิ์ 401/403, validation 400, 409 overlap, **จองพร้อมกัน 2 request ต้องสำเร็จแค่ 1** |
| Component         | Vitest + Testing Library + MSW    | `apps/web` `*.test.tsx`      | form validation, สถานะ loading/error/empty                                                  |
| E2E               | Playwright                        | `e2e/`                       | login → จอง → เห็นใน My Bookings → ยกเลิก; admin สร้างห้อง                                      |

เป้าหมาย coverage: service/policy ≥ 80% · ทุก endpoint มี integration test อย่างน้อย happy path + error หลัก

---

## 9. Scripts (root `package.json`)

| Script                         | ทำอะไร                              |
| ------------------------------ | ----------------------------------- |
| `pnpm db:up`                   | `docker compose up -d postgres`     |
| `pnpm db:migrate`              | `prisma migrate dev`                |
| `pnpm db:seed`                 | ใส่ข้อมูลตัวอย่าง                        |
| `pnpm dev`                     | รัน web (:5173) + api (:3000) พร้อมกัน |
| `pnpm lint` / `pnpm typecheck` | ตรวจทุก package                      |
| `pnpm test`                    | unit + integration                  |
| `pnpm test:e2e`                | Playwright                          |
| `pnpm build`                   | build shared → api → web            |

### Setup ครั้งแรก

```bash
pnpm install
cp .env.example .env
pnpm db:up && pnpm db:migrate && pnpm db:seed
pnpm dev
```

---

## 10. CI/CD

```
PR / push main
  └─ GitHub Actions (service: postgres:16)
       1. pnpm install --frozen-lockfile
       2. lint + typecheck
       3. prisma migrate deploy (test DB)
       4. test (unit + integration)
       5. build
       6. e2e (เฉพาะ main)
main เขียว ─► deploy
       web → static hosting (dist/)
       api → Node container  + prisma migrate deploy ก่อน start
       db  → managed PostgreSQL (เปิด automated backup — NFR-REL-004)
```

---

## 11. Architecture Decision Records (สรุป)

| #      | การตัดสินใจ                      | ทางเลือกที่ไม่เลือก                         | เหตุผล                                          |
| ------ | ------------------------------ | -------------------------------------- | ---------------------------------------------- |
| ADR-01 | Monorepo pnpm                  | แยก 2 repo                             | แชร์ schema/type, เปลี่ยน API กับ UI ใน PR เดียว    |
| ADR-02 | JWT ใน HttpOnly cookie         | localStorage + Bearer                  | JS อ่าน token ไม่ได้ ลดความเสี่ยง XSS (NFR-SEC-002) |
| ADR-03 | กันจองซ้อนด้วย EXCLUDE constraint | เช็กด้วย SELECT ใน service               | กัน race condition ได้จริงที่ระดับ DB (NFR-REL-002)  |
| ADR-04 | Feature-based folders          | แยกตามชนิดไฟล์ (controllers/, services/) | โค้ดของ feature เดียวอยู่ด้วยกัน หาง่าย ลบง่าย         |
| ADR-05 | Cancel = เปลี่ยนสถานะ (soft)     | ลบแถว                                  | เก็บประวัติ (FR-BOOK-007)                         |
| ADR-06 | Zod schema ใน shared           | validate แยกสองฝั่ง                      | กฎตรงกันเสมอ, type infer ได้                     |
