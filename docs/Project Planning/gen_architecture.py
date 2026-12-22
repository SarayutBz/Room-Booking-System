"""Generate the System Architecture diagram (draw.io) for Room Booking System.
Usage: python gen_architecture.py architecture/system-architecture.drawio
"""
import sys, html

out = sys.argv[1]
cells = []

def esc(s):
    return html.escape(s, quote=True).replace("\n", "&#xa;")

S = {
    "group": "rounded=1;whiteSpace=wrap;html=1;arcSize=3;verticalAlign=top;align=left;spacingLeft=14;spacingTop=8;fontSize=16;fontStyle=1;",
    "box":   "rounded=1;whiteSpace=wrap;html=1;arcSize=10;fillColor=#FFFFFF;fontSize=12;",
    "db":    "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=14;fillColor=#DCFCE7;strokeColor=#16A34A;fontSize=12;",
    "actor": "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;fillColor=#FFFFFF;strokeColor=#374151;fontSize=12;",
    "note":  "shape=note;whiteSpace=wrap;html=1;fillColor=#FFF7D6;strokeColor=#E5C25C;align=left;verticalAlign=top;spacingLeft=10;spacingTop=6;size=14;fontSize=12;",
    "title": "text;html=1;fontSize=24;fontStyle=1;align=left;verticalAlign=middle;",
    "sub":   "text;html=1;fontSize=13;fontColor=#6B7280;align=left;verticalAlign=middle;",
    "label": "text;html=1;fontSize=11;fontColor=#374151;align=center;verticalAlign=middle;",
}
E = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#374151;fontSize=11;labelBackgroundColor=#FFFFFF;"
EB = E + "startArrow=block;startFill=1;strokeWidth=2;"
ED = E + "dashed=1;strokeColor=#6B7280;"

def node(id, label, x, y, w, h, kind, extra=""):
    cells.append(f'<mxCell id="{id}" value="{esc(label)}" style="{S[kind]}{extra}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

def edge(id, s, t, label="", style=E, exit=None, entry=None, pts=None):
    st = style
    if exit: st += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
    if entry: st += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
    geo = '<mxGeometry relative="1" as="geometry">'
    if pts:
        geo += '<Array as="points">' + "".join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts) + '</Array>'
    geo += '</mxGeometry>'
    cells.append(f'<mxCell id="{id}" value="{esc(label)}" style="{st}" edge="1" parent="1" source="{s}" target="{t}">{geo}</mxCell>')

node("t1", "Room Booking System — System Architecture", 40, 10, 1000, 40, "title")
node("t2", "React SPA + Express REST API + PostgreSQL · Monorepo (apps/web, apps/api, packages/shared) · อ้างอิง NFR-SEC, NFR-REL, NFR-DEP",
     40, 48, 1400, 24, "sub")

TOP = 100
# ---------------- Users ----------------
node("users", "Employee / Admin\n(Browser: desktop & mobile)", 60, TOP + 250, 40, 70, "actor")

# ---------------- Frontend ----------------
FX, FW = 220, 380
node("fe", "Frontend — apps/web\nReact + TypeScript + Vite (SPA)", FX, TOP, FW, 600, "group",
     "fillColor=#EEF2FF;strokeColor=#4F46E5;")
fe_layers = [
    ("fe1", "Routes — React Router\nProtectedRoute: ต้อง login + เช็ก role\n(Employee / Admin)"),
    ("fe2", "Pages / Features\nauth · rooms · bookings\n(01–08 ตาม Figma)"),
    ("fe3", "Forms — React Hook Form + Zod\nvalidate ก่อนส่ง (UX เท่านั้น)"),
    ("fe4", "Server state — TanStack Query\ncache · loading / error / empty states"),
    ("fe5", "API client (fetch)\ncredentials: 'include' → ส่ง cookie อัตโนมัติ"),
]
y = TOP + 70
for i, (id, lbl) in enumerate(fe_layers):
    node(id, lbl, FX + 30, y, FW - 60, 70, "box", "strokeColor=#4F46E5;")
    if i:
        edge(f"fe_e{i}", fe_layers[i - 1][0], id)
    y += 104

# ---------------- Backend ----------------
BX, BW = 760, 420
node("be", "Backend — apps/api\nNode.js + Express + TypeScript (REST API)", BX, TOP, BW, 790, "group",
     "fillColor=#F5F3FF;strokeColor=#7C3AED;")
be_layers = [
    ("be1", "Security middleware\nhelmet · cors (allow web origin) · rate limit /auth", "#7C3AED"),
    ("be2", "authenticate\nอ่าน JWT จาก HttpOnly cookie → req.user", "#7C3AED"),
    ("be3", "authorize(role) + ownership check\nไม่เชื่อ role / userId จาก client (NFR-SEC-003)", "#7C3AED"),
    ("be4", "validate(schema) — Zod\nbody · params · query (NFR-SEC-004)", "#7C3AED"),
    ("be5", "Routers → Controllers\n/auth · /rooms · /bookings", "#7C3AED"),
    ("be6", "Services — business rules\nเช็กห้อง ACTIVE · capacity · เวลาชน (transaction)", "#7C3AED"),
    ("be7", "Prisma Client (ORM)\nparameterized queries · migrations", "#7C3AED"),
]
y = TOP + 70
for i, (id, lbl, c) in enumerate(be_layers):
    node(id, lbl, BX + 30, y, BW - 60, 62, "box", f"strokeColor={c};")
    if i:
        edge(f"be_e{i}", be_layers[i - 1][0], id)
    y += 88
node("be8", "Error handler middleware\nแปลง error → { code, message } + HTTP status\n(400 · 401 · 403 · 404 · 409 · 500) · ไม่ส่ง stack trace",
     BX + 30, y + 6, BW - 60, 62, "box", "strokeColor=#DC2626;fillColor=#FEF2F2;")
edge("be_err", "be5", "be8", "throw", ED, exit=(1, 0.5), entry=(1, 0.5), pts=[(BX + BW - 10, TOP + 70 + 4 * 88 + 31), (BX + BW - 10, y + 37)])

# ---------------- Database ----------------
DX = 1300
node("db", "PostgreSQL 16\nusers · rooms · bookings\nEXCLUDE constraint กันจองซ้อน\n(btree_gist)", DX, TOP + 560, 240, 130, "db")
node("dbnote", "Docker Compose (dev)\nservice: postgres + volume\nConnection pool ผ่าน Prisma", DX, TOP + 710, 240, 70, "note")

# ---------------- Main connections ----------------
edge("c1", "users", "fe1", "เปิดเว็บ", E, exit=(1, 0.3), entry=(0, 0.5))
node("c2lbl", "HTTPS · REST / JSON\n\nCookie:\naccess_token\n(HttpOnly, Secure,\nSameSite)", 606, TOP + 230, 122, 110, "label", "fontStyle=1;")
edge("c2", "fe5", "be1", "",
     EB, exit=(1, 0.5), entry=(0, 0.5), pts=[(735, TOP + 70 + 4 * 104 + 35), (735, TOP + 101)])
edge("c3", "be7", "db", "SQL (TCP 5432)", EB, exit=(1, 0.5), entry=(0, 0.5), pts=[(1240, TOP + 70 + 6 * 88 + 31), (1240, TOP + 625)])

# ---------------- Shared package ----------------
node("shared", "packages/shared\nZod schemas + TypeScript types\n(เช่น CreateBookingInput, Room, Booking)", 260, TOP + 680, 300, 76, "box",
     "fillColor=#FEF3C7;strokeColor=#D97706;")
edge("s1", "shared", "fe", "import", ED, exit=(0.5, 0), entry=(0.2, 1))
edge("s2", "shared", "be", "import", ED, exit=(1, 0.5), entry=(0, 0.856), pts=[(700, TOP + 718), (700, TOP + 676)])

# ---------------- Security notes ----------------
node("secnote",
     "Security (NFR-SEC)\n"
     "• รหัสผ่าน hash ด้วย bcrypt / Argon2id — ไม่ส่งกลับใน response / log\n"
     "• JWT อายุสั้น เก็บใน HttpOnly cookie (JS อ่านไม่ได้ → ลดความเสี่ยง XSS)\n"
     "• Logout = ล้าง cookie; token หมดอายุ → 401 → Frontend พาไป Login\n"
     "• CORS อนุญาตเฉพาะ origin ของ Frontend\n"
     "• Secrets (DATABASE_URL, JWT_SECRET) อยู่ใน .env — ห้าม commit\n"
     "• Production ใช้ HTTPS เท่านั้น",
     1300, TOP, 470, 160, "note")
node("relnote",
     "Reliability (NFR-REL-001/002)\n"
     "• สร้าง/แก้การจองใน prisma.$transaction\n"
     "• DB constraint เป็นด่านสุดท้ายกัน race condition\n"
     "• constraint error 23P01 → Service แปลงเป็น 409 Conflict\n"
     "• Frontend แสดง \"ช่วงเวลานี้ถูกจองแล้ว\" แล้ว refetch ตาราง",
     1300, TOP + 190, 470, 120, "note")
node("flownote",
     "ตัวอย่าง: POST /api/bookings\n"
     "1. Frontend validate ด้วย Zod แล้วส่ง request + cookie\n"
     "2. authenticate → authorize → validate\n"
     "3. Service เช็กห้อง ACTIVE, attendees ≤ capacity\n"
     "4. INSERT ใน transaction → DB เช็กเวลาชน\n"
     "5. 201 Created หรือ 409 Conflict กลับไปที่ TanStack Query",
     1300, TOP + 340, 470, 130, "note")

# ---------------- Environments ----------------
EY = TOP + 880
node("env", "Environments & Tooling (NFR-DEP)", 40, EY, 1730, 230, "group", "fillColor=#F9FAFB;strokeColor=#9CA3AF;")
node("dev", "Development\n• docker compose up → PostgreSQL\n• pnpm dev → web (Vite :5173) + api (:3000)\n• .env.example สำหรับ setup\n• prisma migrate dev + seed",
     70, EY + 50, 400, 150, "box", "align=left;spacingLeft=10;strokeColor=#6B7280;")
node("test", "Testing\n• Vitest — unit (services, utils)\n• Supertest — API integration กับ DB ทดสอบ\n   (เช่น จองซ้อนพร้อมกันต้องได้ 409)\n• Playwright — E2E flow จอง / ยกเลิก",
     500, EY + 50, 400, 150, "box", "align=left;spacingLeft=10;strokeColor=#6B7280;")
node("ci", "CI (GitHub Actions)\n• lint + typecheck\n• test ทั้งหมดกับ Postgres service\n• build web + api",
     930, EY + 50, 380, 150, "box", "align=left;spacingLeft=10;strokeColor=#6B7280;")
node("prod", "Production\n• Frontend: static hosting (build จาก Vite)\n• API: Node server / container\n• DB: managed PostgreSQL + backup (NFR-REL-004)\n• HTTPS · env vars แยกจาก dev (NFR-DEP-001)",
     1340, EY + 50, 400, 150, "box", "align=left;spacingLeft=10;strokeColor=#6B7280;")
edge("p1", "dev", "test", "", ED)
edge("p2", "test", "ci", "", ED)
edge("p3", "ci", "prod", "deploy", ED)

xml = ('<mxfile host="app.diagrams.net" type="device"><diagram id="arch" name="System Architecture">'
       '<mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
       'pageScale="1" pageWidth="1820" pageHeight="1240" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
       + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
with open(out, "w", encoding="utf-8") as f:
    f.write(xml)
print("cells", len(cells))
