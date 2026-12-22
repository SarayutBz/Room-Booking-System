"""Generate Sequence Diagrams (draw.io, 2 pages) for Room Booking System.
Usage: python gen_sequence.py sequence/sequence-diagrams.drawio
"""
import sys, html

def esc(s):
    return html.escape(s, quote=True).replace("\n", "&#xa;")

TITLE = "text;html=1;fontSize=24;fontStyle=1;align=left;verticalAlign=middle;"
SUB = "text;html=1;fontSize=13;fontColor=#6B7280;align=left;verticalAlign=middle;"
NOTE = "shape=note;whiteSpace=wrap;html=1;fillColor=#FFF7D6;strokeColor=#E5C25C;align=left;verticalAlign=top;spacingLeft=8;spacingTop=4;size=12;fontSize=11;"
CALL = "html=1;endArrow=block;endFill=1;strokeColor=#111827;fontSize=12;align=left;verticalAlign=bottom;labelBackgroundColor=#FFFFFF;"
RET = "html=1;endArrow=open;endFill=0;dashed=1;strokeColor=#6B7280;fontColor=#374151;fontSize=12;align=left;verticalAlign=bottom;labelBackgroundColor=#FFFFFF;"
ERR = "html=1;endArrow=open;endFill=0;dashed=1;strokeColor=#DC2626;fontColor=#DC2626;fontSize=12;align=left;verticalAlign=bottom;labelBackgroundColor=#FFFFFF;"
OK = "html=1;endArrow=open;endFill=0;dashed=1;strokeColor=#16A34A;fontColor=#15803D;fontSize=12;align=left;verticalAlign=bottom;labelBackgroundColor=#FFFFFF;"


class Seq:
    def __init__(self, title, sub, participants, gap=300, x0=60):
        self.cells, self.n, self.acts = [], 0, []
        self.x = {}
        self.top = 110
        self.add_text(title, 40, 10, 1400, 40, TITLE)
        self.add_text(sub, 40, 48, 1600, 24, SUB)
        for i, (key, label, kind, color) in enumerate(participants):
            cx = x0 + 90 + i * gap
            self.x[key] = cx
        self.participants = participants
        self.width = x0 + 180 + (len(participants) - 1) * gap

    def id(self):
        self.n += 1
        return f"c{self.n}"

    def add_text(self, label, x, y, w, h, style):
        self.cells.append(f'<mxCell id="{self.id()}" value="{esc(label)}" style="{style}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def finish_lifelines(self, bottom):
        out = []
        for key, label, kind, color in self.participants:
            cx = self.x[key]
            if kind == "actor":
                style = (f"shape=umlLifeline;participant=umlActor;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;container=0;"
                         f"collapsible=0;recursiveResize=0;verticalAlign=top;spacingTop=36;outlineConnect=0;size=50;fontSize=13;fontStyle=1;"
                         f"fillColor={color};strokeColor=#374151;")
                w = 40
            else:
                style = (f"shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;container=0;collapsible=0;"
                         f"recursiveResize=0;outlineConnect=0;size=56;fontSize=13;fontStyle=1;fillColor={color};strokeColor=#374151;")
                w = 170
            out.append(f'<mxCell id="ll_{key}" value="{esc(label)}" style="{style}" vertex="1" parent="1">'
                       f'<mxGeometry x="{cx - w / 2}" y="{self.top}" width="{w}" height="{bottom - self.top}" as="geometry"/></mxCell>')
        # lifelines first so messages draw on top
        self.cells = self.cells[:2] + out + self.acts + self.cells[2:]

    def act(self, key, y1, y2):
        cx = self.x[key]
        self.acts.append(f'<mxCell id="{self.id()}" value="" style="html=1;fillColor=#E5E7EB;strokeColor=#6B7280;" vertex="1" parent="1">'
                          f'<mxGeometry x="{cx - 6}" y="{y1}" width="12" height="{y2 - y1}" as="geometry"/></mxCell>')

    def msg(self, y, a, b, label, style=CALL):
        xa, xb = self.x[a], self.x[b]
        if a == b:  # self message: small loop to the right
            self.cells.append(
                f'<mxCell id="{self.id()}" value="{esc(label)}" style="{style.replace("align=left;verticalAlign=bottom;", "align=left;verticalAlign=middle;spacingLeft=4;")}" edge="1" parent="1">'
                f'<mxGeometry relative="1" as="geometry"><mxPoint x="{xa + 6}" y="{y}" as="sourcePoint"/>'
                f'<mxPoint x="{xa + 6}" y="{y + 24}" as="targetPoint"/>'
                f'<Array as="points"><mxPoint x="{xa + 40}" y="{y}"/><mxPoint x="{xa + 40}" y="{y + 24}"/></Array>'
                f'<mxPoint x="0" y="0" as="offset"/></mxGeometry></mxCell>')
            # move label to the right of the loop
            self.cells[-1] = self.cells[-1].replace('edge="1"', 'edge="1"', 1)
            return
        sx = xa + (6 if xb > xa else -6)
        tx = xb + (-6 if xb > xa else 6)
        # label sits above the arrow, starting near the left end
        self.cells.append(f'<mxCell id="{self.id()}" value="{esc(label)}" style="{style}" edge="1" parent="1">'
                          f'<mxGeometry relative="1" as="geometry"><mxPoint x="{sx}" y="{y}" as="sourcePoint"/>'
                          f'<mxPoint x="{tx}" y="{y}" as="targetPoint"/><mxPoint x="{-abs(tx - sx) / 2 + 10}" y="-2" as="offset"/></mxGeometry></mxCell>')

    def frag(self, x1, y1, x2, y2, kind, guard, dividers=()):
        """kind: alt/opt; dividers: [(y, guard)]"""
        self.cells.append(f'<mxCell id="{self.id()}" value="" style="rounded=0;html=1;fillColor=none;strokeColor=#6366F1;strokeWidth=1.5;" vertex="1" parent="1">'
                          f'<mxGeometry x="{x1}" y="{y1}" width="{x2 - x1}" height="{y2 - y1}" as="geometry"/></mxCell>')
        self.cells.append(f'<mxCell id="{self.id()}" value="{kind}" style="shape=card;size=10;direction=south;flipV=1;html=1;fillColor=#6366F1;fontColor=#FFFFFF;fontStyle=1;strokeColor=none;fontSize=12;" vertex="1" parent="1">'
                          f'<mxGeometry x="{x1}" y="{y1}" width="46" height="22" as="geometry"/></mxCell>')
        self.add_text(f"[{guard}]", x1 + 54, y1 + 1, 600, 20, "text;html=1;fontSize=12;fontStyle=3;fontColor=#4338CA;align=left;verticalAlign=middle;")
        for dy, g in dividers:
            self.cells.append(f'<mxCell id="{self.id()}" value="" style="html=1;endArrow=none;dashed=1;strokeColor=#6366F1;strokeWidth=1.5;" edge="1" parent="1">'
                              f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{dy}" as="sourcePoint"/><mxPoint x="{x2}" y="{dy}" as="targetPoint"/></mxGeometry></mxCell>')
            self.add_text(f"[{g}]", x1 + 10, dy + 2, 600, 20, "text;html=1;fontSize=12;fontStyle=3;fontColor=#4338CA;align=left;verticalAlign=middle;")

    def note(self, label, x, y, w, h):
        self.add_text(label, x, y, w, h, NOTE)

    def xml(self, did, name):
        return (f'<diagram id="{did}" name="{esc(name)}"><mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" '
                f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width + 480}" pageHeight="1500" math="0" shadow="0">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(self.cells) + '</root></mxGraphModel></diagram>')


P = [
    ("u", "Employee", "actor", "#FFFFFF"),
    ("fe", "React Frontend\n(apps/web)", "box", "#EEF2FF"),
    ("api", "Express API\n(middleware + controller)", "box", "#F5F3FF"),
    ("svc", "Service\n(Auth / Booking)", "box", "#F5F3FF"),
    ("db", "PostgreSQL\n(via Prisma)", "box", "#DCFCE7"),
]
X1, X2 = 40, 60 + 180 + 4 * 300 + 40  # fragment horizontal span


def login():
    s = Seq("Sequence — Login (FR-AUTH-003, FR-AUTH-005)",
            "POST /api/auth/login · JWT ใน HttpOnly cookie · ข้อความ error เหมือนกันทั้งอีเมลผิดและรหัสผิด", P)
    y = 200
    s.msg(y, "u", "fe", "1. กรอก email + password\nแล้วกด Sign in"); y += 54
    s.msg(y, "fe", "fe", "2. validate ด้วย Zod\n(format / required)"); y += 74
    s.msg(y, "fe", "api", "3. POST /api/auth/login\n{ email, password }"); a0 = y; y += 54
    s.msg(y, "api", "api", "4. rate limit + validate body"); y += 74
    s.msg(y, "api", "svc", "5. login(email, password)"); y += 54
    s.msg(y, "svc", "db", "6. SELECT user WHERE email = $1"); y += 54
    s.msg(y, "db", "svc", "7. user | null", RET); y += 54
    s.msg(y, "svc", "svc", "8. bcrypt.compare(\npassword, password_hash)"); y += 74
    f1 = y - 10
    s.msg(y + 24, "svc", "api", "9a. throw UnauthorizedError", ERR)
    s.msg(y + 68, "api", "fe", "10a. 401 { message:\n\"Invalid email or password\" }", ERR)
    s.msg(y + 112, "fe", "u", "11a. แสดง error ใต้ฟอร์ม", ERR)
    d = y + 140
    s.msg(d + 34, "svc", "svc", "9b. sign JWT\n{ sub: userId, role } exp 1h")
    s.msg(d + 92, "svc", "api", "10b. { user, token }", RET)
    s.msg(d + 136, "api", "fe", "11b. 200 { id, name, role }\nSet-Cookie: access_token;\nHttpOnly; Secure; SameSite=Lax", OK)
    s.msg(d + 196, "fe", "fe", "12b. เก็บ user ใน\nTanStack Query cache")
    s.msg(d + 254, "fe", "u", "13b. นำทางตาม role →\n02 Rooms หรือ 06 Manage Rooms", OK)
    f2 = d + 278
    s.frag(X1, f1, X2, f2, "alt", "ไม่พบ user หรือรหัสผ่านไม่ตรง", [(d, "ถูกต้อง")])
    s.act("api", a0, d + 150)
    s.act("svc", a0 + 100, d + 140)
    y = f2 + 50
    s.add_text("ครั้งถัดไป (เปิดเว็บใหม่ / refresh)", X1, y - 30, 600, 22, "text;html=1;fontSize=14;fontStyle=1;align=left;")
    s.msg(y + 10, "fe", "api", "14. GET /api/auth/me\n(browser แนบ cookie ให้เอง)")
    s.msg(y + 54, "api", "api", "15. authenticate: verify JWT")
    s.msg(y + 112, "api", "fe", "16. 200 user  |  401 → 01 Login", RET)
    bottom = y + 160
    s.note("ทำไมใช้ข้อความ error เดียว\nไม่บอกว่าอีเมลมีอยู่หรือไม่ → ป้องกันการเดาบัญชี (user enumeration)\n\nทำไมใช้ HttpOnly cookie\nJavaScript อ่าน token ไม่ได้ → ลดผลกระทบจาก XSS (NFR-SEC-002)",
           X2 + 30, 200, 380, 150)
    s.finish_lifelines(bottom)
    return s.xml("seq-login", "Sequence – Login")


def booking():
    s = Seq("Sequence — Create Booking (FR-BOOK-001, FR-BOOK-002)",
            "POST /api/bookings · ตรวจสิทธิ์ → validate → เช็กห้อง → INSERT ใน transaction · DB เป็นด่านสุดท้ายกันการจองซ้อน", P)
    y = 200
    s.msg(y, "u", "fe", "1. เลือกช่วงเวลา กรอกข้อมูล\nแล้วกด Confirm booking"); y += 54
    s.msg(y, "fe", "fe", "2. validate ด้วย Zod\n(end > start, attendees > 0)"); y += 74
    s.msg(y, "fe", "api", "3. POST /api/bookings + cookie\n{ roomId, startTime, endTime, ... }"); a0 = y; y += 54
    s.msg(y, "api", "api", "4. authenticate (JWT)\n→ authorize → validate body"); y += 50
    f0 = y
    s.msg(y + 46, "api", "fe", "401 ไม่ได้ login / หมดอายุ\n400 ข้อมูลไม่ถูกต้อง", ERR)
    y += 70
    s.frag(X1, f0, X2, y, "opt", "token ไม่ถูกต้อง หรือ body ไม่ผ่าน validation")
    y += 34
    s.msg(y, "api", "svc", "5. createBooking(req.user.id, input)\n(userId มาจาก token ไม่ใช่ body)"); y += 54
    s.msg(y, "svc", "db", "6. SELECT room WHERE id = $1"); y += 54
    s.msg(y, "db", "svc", "7. room { status, capacity }", RET); y += 40
    f1 = y
    s.msg(y + 46, "svc", "api", "throw 404 / 422\n(ห้อง INACTIVE / คนเกินความจุ)", ERR)
    s.msg(y + 94, "api", "fe", "404 / 422 { message }", ERR)
    y += 116
    s.frag(X1, f1, X2, y, "opt", "ไม่พบห้อง, ห้องปิดใช้งาน หรือคนเกินความจุ")
    y += 34
    s.msg(y, "svc", "db", "8. BEGIN →\nINSERT INTO bookings"); y += 46
    s.msg(y, "db", "db", "9. ตรวจ EXCLUDE constraint\n(room_id =, tstzrange &&)"); y += 70
    f2 = y
    s.msg(y + 30, "db", "svc", "10a. new booking row → COMMIT", OK)
    s.msg(y + 74, "svc", "api", "11a. booking", RET)
    s.msg(y + 118, "api", "fe", "12a. 201 Created { booking }", OK)
    s.msg(y + 162, "fe", "fe", "13a. invalidate queries\n['bookings'], ['rooms', id]")
    s.msg(y + 220, "fe", "u", "14a. toast \"จองสำเร็จ\"\n→ 04 My Bookings", OK)
    d = y + 246
    s.msg(d + 34, "db", "svc", "10b. ERROR 23P01\n→ ROLLBACK", ERR)
    s.msg(d + 78, "svc", "api", "11b. throw ConflictError", ERR)
    s.msg(d + 122, "api", "fe", "12b. 409 Conflict\n{ code: \"BOOKING_OVERLAP\" }", ERR)
    s.msg(d + 166, "fe", "fe", "13b. refetch\nตารางเวลาของห้อง")
    s.msg(d + 224, "fe", "u", "14b. \"ช่วงเวลานี้ถูกจองแล้ว\"\nให้เลือกเวลาใหม่", ERR)
    f3 = d + 250
    s.frag(X1, f2, X2, f3, "alt", "ไม่มีการจองทับซ้อน", [(d, "มีการจองทับซ้อน (รวมกรณี 2 คนกดพร้อมกัน)")])
    s.act("api", a0, d + 136)
    s.act("svc", a0 + 150, d + 92)
    s.act("db", a0 + 194, d + 48)
    bottom = f3 + 50
    s.note("ทำไมไม่ SELECT เช็กเวลาชนก่อน INSERT อย่างเดียว\nถ้า 2 request เช็กพร้อมกัน ทั้งคู่จะเห็นว่า \"ว่าง\" แล้ว INSERT ได้ทั้งคู่ (race condition)\n\nEXCLUDE constraint ให้ PostgreSQL ตัดสินในจังหวะ INSERT → รับได้แค่อันเดียวเสมอ (NFR-REL-002)\n\nFrontend เช็กช่องที่ถูกจองไว้ก่อนเพื่อ UX เท่านั้น",
           X2 + 30, 200, 380, 210)
    s.note("Edit (FR-BOOK-004) ใช้ flow เดียวกัน\nPATCH /api/bookings/:id + เช็กว่า booking.user_id = req.user.id (AUTHZ-003)\n\nCancel (FR-BOOK-005)\nPATCH /api/bookings/:id/cancel → status = CANCELLED → ช่องเวลาว่างทันที",
           X2 + 30, 440, 380, 150)
    s.finish_lifelines(bottom)
    return s.xml("seq-booking", "Sequence – Create Booking")


if __name__ == "__main__":
    out = sys.argv[1]
    xml = '<mxfile host="app.diagrams.net" type="device">' + login() + booking() + '</mxfile>'
    with open(out, "w", encoding="utf-8") as f:
        f.write(xml)
    print("ok")
