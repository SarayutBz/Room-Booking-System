"""Generate the ER Diagram (draw.io) for Room Booking System.
Usage: python gen_erd.py er_diagram/er-diagram.drawio
"""
import sys, html

out = sys.argv[1]
cells = []

def esc(s):
    return html.escape(s, quote=True).replace("\n", "&#xa;")

def add(xml):
    cells.append(xml)

ROW_H = 26
COLORS = {
    "users":    ("#DBEAFE", "#2563EB"),
    "rooms":    ("#DCFCE7", "#16A34A"),
    "bookings": ("#EEF2FF", "#4F46E5"),
}

def table(tid, name, x, y, cols, w=360):
    """cols: list of (key, column, type, extra). key in {'PK','FK','UQ',''}."""
    fill, stroke = COLORS[tid]
    h = 34 + ROW_H * len(cols)
    add(f'<mxCell id="{tid}" value="{esc(name)}" style="shape=table;startSize=34;container=1;collapsible=0;childLayout=tableLayout;'
        f'fixedRows=1;rowLines=1;fontStyle=1;align=center;resizeLast=1;html=1;fontSize=15;fillColor={fill};strokeColor={stroke};" '
        f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    widths = (44, 150, w - 44 - 150)
    for i, (key, col, typ, extra) in enumerate(cols):
        rid = f"{tid}_r{i}"
        bold = "fontStyle=5;" if key == "PK" else ("fontStyle=2;" if key == "FK" else "")
        add(f'<mxCell id="{rid}" value="" style="shape=tableRow;horizontal=0;startSize=0;swimlaneHead=0;swimlaneBody=0;fillColor=none;'
            f'collapsible=0;dropTarget=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;top=0;left=0;right=0;bottom={1 if key == "PK" else 0};html=1;strokeColor={stroke};" '
            f'vertex="1" parent="{tid}"><mxGeometry y="{34 + i * ROW_H}" width="{w}" height="{ROW_H}" as="geometry"/></mxCell>')
        texts = (key, col, typ + (f"  {extra}" if extra else ""))
        x0 = 0
        for j, t in enumerate(texts):
            style = ("shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=0;html=1;overflow=hidden;"
                     f"align={'center' if j == 0 else 'left'};spacingLeft={0 if j == 0 else 6};fontSize=12;"
                     + (bold if j == 1 else "") + ("fontColor=#6B7280;" if j == 2 else ""))
            add(f'<mxCell id="{rid}_c{j}" value="{esc(t)}" style="{style}" vertex="1" parent="{rid}">'
                f'<mxGeometry x="{x0}" width="{widths[j]}" height="{ROW_H}" as="geometry"><mxRectangle width="{widths[j]}" height="{ROW_H}" as="alternateBounds"/></mxGeometry></mxCell>')
            x0 += widths[j]
    return h

def text(id, label, x, y, w, h, style):
    add(f'<mxCell id="{id}" value="{esc(label)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

NOTE = "shape=note;whiteSpace=wrap;html=1;fillColor=#FFF7D6;strokeColor=#E5C25C;align=left;verticalAlign=top;spacingLeft=10;spacingTop=6;size=14;fontSize=12;"
TITLE = "text;html=1;fontSize=24;fontStyle=1;align=left;verticalAlign=middle;"
SUB = "text;html=1;fontSize=13;fontColor=#6B7280;align=left;verticalAlign=middle;"

text("t1", "Room Booking System — ER Diagram", 40, 10, 900, 40, TITLE)
text("t2", "PostgreSQL + Prisma · v1.0 (MVP) · อ้างอิง FR-AUTH, FR-ROOM, FR-BOOK และ NFR-DATA", 40, 48, 1200, 24, SUB)

TOP = 110
users = [
    ("PK", "id", "UUID", "default gen_random_uuid()"),
    ("", "name", "VARCHAR(100)", "NOT NULL"),
    ("UQ", "email", "VARCHAR(255)", "NOT NULL, UNIQUE"),
    ("", "password_hash", "VARCHAR(255)", "NOT NULL (bcrypt)"),
    ("", "role", "user_role", "NOT NULL, default EMPLOYEE"),
    ("", "created_at", "TIMESTAMPTZ", "default now()"),
    ("", "updated_at", "TIMESTAMPTZ", ""),
]
bookings = [
    ("PK", "id", "UUID", ""),
    ("FK", "user_id", "UUID", "NOT NULL → users.id"),
    ("FK", "room_id", "UUID", "NOT NULL → rooms.id"),
    ("", "title", "VARCHAR(150)", "NOT NULL"),
    ("", "attendees", "INTEGER", "CHECK (attendees > 0)"),
    ("", "start_time", "TIMESTAMPTZ", "NOT NULL"),
    ("", "end_time", "TIMESTAMPTZ", "NOT NULL, CHECK (end_time > start_time)"),
    ("", "status", "booking_status", "NOT NULL, default CONFIRMED"),
    ("", "cancelled_at", "TIMESTAMPTZ", "NULL"),
    ("", "created_at", "TIMESTAMPTZ", "default now()"),
    ("", "updated_at", "TIMESTAMPTZ", ""),
]
rooms = [
    ("PK", "id", "UUID", ""),
    ("UQ", "name", "VARCHAR(100)", "NOT NULL, UNIQUE"),
    ("", "capacity", "INTEGER", "NOT NULL, CHECK (capacity > 0)"),
    ("", "location", "VARCHAR(100)", "e.g. Floor 3"),
    ("", "facilities", "TEXT[]", "e.g. {TV, Whiteboard}"),
    ("", "description", "TEXT", "NULL"),
    ("", "status", "room_status", "NOT NULL, default ACTIVE"),
    ("", "created_at", "TIMESTAMPTZ", "default now()"),
    ("", "updated_at", "TIMESTAMPTZ", ""),
]
UX, BX, RX = 40, 690, 1410
table("users", "users", UX, TOP + 40, users, 470)
hb = table("bookings", "bookings", BX, TOP, bookings, 560)
table("rooms", "rooms", RX, TOP + 40, rooms, 500)

# Relationships: row-to-row, users on the left side of bookings, rooms on the right side -> no crossings
ER = "edgeStyle=entityRelationEdgeStyle;html=1;fontSize=12;strokeColor=#374151;strokeWidth=1.5;labelBackgroundColor=#FFFFFF;"
add(f'<mxCell id="rel1" value="" style="{ER}startArrow=ERmandOne;startFill=0;endArrow=ERzeroToMany;endFill=0;" edge="1" parent="1" '
    f'source="users_r0" target="bookings_r1"><mxGeometry relative="1" as="geometry"/></mxCell>')
add(f'<mxCell id="rel2" value="" style="{ER}startArrow=ERmandOne;startFill=0;endArrow=ERzeroToMany;endFill=0;" edge="1" parent="1" '
    f'source="rooms_r0" target="bookings_r2"><mxGeometry relative="1" as="geometry"/></mxCell>')

LBL = "text;html=1;fontSize=12;fontStyle=1;align=center;verticalAlign=middle;fontColor=#374151;"
text("lbl1", "1 user : N bookings", UX + 470 + 15, TOP + 40 + 34 - 26, 150, 22, LBL)
text("lbl2", "1 room : N bookings", BX + 560 + 5, TOP + 34 + 2 * ROW_H - 26, 150, 22, LBL)

# Enums
EY = TOP + hb + 50
text("enums",
     "Enums\n"
     "• user_role: ADMIN | EMPLOYEE\n"
     "• room_status: ACTIVE | INACTIVE\n"
     "• booking_status: CONFIRMED | CANCELLED\n\n"
     "Upcoming / Past ไม่ได้เก็บใน DB — คำนวณจาก end_time เทียบกับ now()\n"
     "(Upcoming = CONFIRMED และ end_time > now())",
     UX, EY, 470, 160, NOTE)

text("constraints",
     "กันการจองซ้อน (FR-BOOK-002) — ทำที่ระดับ Database\n"
     "CREATE EXTENSION btree_gist;\n"
     "ALTER TABLE bookings ADD CONSTRAINT no_overlap\n"
     "  EXCLUDE USING gist (\n"
     "    room_id WITH =,\n"
     "    tstzrange(start_time, end_time, '[)') WITH &&\n"
     "  ) WHERE (status = 'CONFIRMED');\n\n"
     "• '[)' = จบ 15:00 แล้วอีกคนเริ่ม 15:00 ได้\n"
     "• การจองที่ CANCELLED ไม่นับ → ช่องเวลาว่างทันที\n"
     "• 2 request พร้อมกัน → DB ปฏิเสธอันที่สอง (error 23P01) → API ตอบ 409 Conflict",
     BX, EY, 560, 230, NOTE + "fontFamily=Consolas;")

text("indexes",
     "Indexes\n"
     "• bookings (room_id, start_time) — ดูตารางเวลาของห้องรายวัน\n"
     "• bookings (user_id, start_time DESC) — My Bookings / History\n"
     "• bookings (status) — กรองใน All Bookings\n"
     "• users (email) UNIQUE, rooms (name) UNIQUE\n\n"
     "Delete rules\n"
     "• users → bookings: ON DELETE RESTRICT\n"
     "• rooms → bookings: ON DELETE RESTRICT\n"
     "  ห้องที่มีประวัติการจอง ให้ตั้ง status = INACTIVE แทนการลบ\n"
     "  (FR-ROOM-005 + หมายเหตุใน Functional Requirements)",
     RX, EY, 500, 230, NOTE)

text("authz",
     "Authorization ที่ผูกกับข้อมูล (AUTHZ-003 Booking Ownership)\n"
     "• Employee แก้ไข/ยกเลิกได้เมื่อ bookings.user_id = ผู้ใช้ที่ login อยู่\n"
     "• Admin ดูได้ทุก booking (ส่วนแก้ไข/ยกเลิกของคนอื่น = Open Question)\n"
     "• จองได้เฉพาะห้องที่ rooms.status = ACTIVE และ attendees ≤ capacity",
     UX, EY + 260, 1870, 90, NOTE)

text("legend",
     "Legend: PK = Primary Key (ขีดเส้นใต้) · FK = Foreign Key (ตัวเอียง) · UQ = Unique · "
     "เส้น ┼── ○< = หนึ่ง (บังคับ) ต่อ ศูนย์ถึงหลาย",
     UX, EY + 370, 1400, 24, SUB)

xml = ('<mxfile host="app.diagrams.net" type="device"><diagram id="erd" name="ER Diagram">'
       '<mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
       'pageScale="1" pageWidth="1960" pageHeight="1000" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
       + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
with open(out, "w", encoding="utf-8") as f:
    f.write(xml)
print("cells", len(cells))
