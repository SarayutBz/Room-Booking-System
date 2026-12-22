import sys, html
out = sys.argv[1]

cells = []
def esc(s): return html.escape(s, quote=True).replace("\n", "&#xa;")

S = {
 "start": "ellipse;whiteSpace=wrap;html=1;fillColor=#1F2937;fontColor=#FFFFFF;strokeColor=none;fontStyle=1;",
 "end":   "ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#1F2937;strokeWidth=3;fontStyle=1;",
 "page":  "rounded=1;whiteSpace=wrap;html=1;fillColor=#EEF2FF;strokeColor=#4F46E5;fontColor=#111827;arcSize=12;",
 "act":   "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#6B7280;fontColor=#111827;arcSize=12;",
 "dec":   "rhombus;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#D97706;fontColor=#111827;",
 "ok":    "rounded=1;whiteSpace=wrap;html=1;fillColor=#DCFCE7;strokeColor=#16A34A;fontColor=#111827;arcSize=12;",
 "err":   "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#DC2626;fontColor=#111827;arcSize=12;",
 "dlg":   "rounded=1;whiteSpace=wrap;html=1;fillColor=#EEF2FF;strokeColor=#4F46E5;dashed=1;fontColor=#111827;arcSize=12;",
 "note":  "shape=note;whiteSpace=wrap;html=1;fillColor=#FFF7D6;strokeColor=#E5C25C;align=left;verticalAlign=top;spacingLeft=8;spacingTop=4;size=14;fontSize=11;",
 "lane":  "swimlane;horizontal=0;startSize=36;html=1;fontStyle=1;fontSize=14;fillColor=%s;strokeColor=#9CA3AF;swimlaneFillColor=%s;",
 "title": "text;html=1;fontSize=24;fontStyle=1;align=left;verticalAlign=middle;",
 "sub":   "text;html=1;fontSize=13;fontColor=#6B7280;align=left;verticalAlign=middle;",
}
E = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#374151;fontSize=11;labelBackgroundColor=#FFFFFF;"
EY = E + "strokeColor=#16A34A;fontColor=#16A34A;"
EN = E + "strokeColor=#DC2626;fontColor=#DC2626;"
ED = E + "dashed=1;strokeColor=#6B7280;"

def node(id, label, x, y, kind, w=160, h=60, parent="1"):
    cells.append(f'<mxCell id="{id}" value="{esc(label)}" style="{S[kind]}" vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
def dec(id, label, x, y): node(id, label, x, y, "dec", 140, 90)
def edge(id, s, t, label="", style=E, pts=None, exit=None, entry=None):
    st = style
    if exit: st += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
    if entry: st += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
    geo = '<mxGeometry relative="1" as="geometry">'
    if pts:
        geo += '<Array as="points">' + "".join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts) + '</Array>'
    geo += '</mxGeometry>'
    cells.append(f'<mxCell id="{id}" value="{esc(label)}" style="{st}" edge="1" parent="1" source="{s}" target="{t}">{geo}</mxCell>')

def lane(id, label, y, h, fill, bg):
    cells.append(f'<mxCell id="{id}" value="{esc(label)}" style="{S["lane"] % (fill, bg)}" vertex="1" parent="1"><mxGeometry x="20" y="{y}" width="2560" height="{h}" as="geometry"/></mxCell>')

# Title
node("t1", "Room Booking System — User Flow", 20, 10, "title", 900, 40)
node("t2", "v1.0 (MVP) · อ้างอิง Functional Requirements, User Roles & Permissions และหน้าจอใน Figma (01–08, M01–M09)", 20, 48, "sub", 1400, 24)

# Lanes (drawn first so nodes sit on top)
L1, L2, L3 = 100, 640, 1180
lane("lane1", "Authentication", L1, 480, "#E5E7EB", "#F9FAFB")
lane("lane2", "Employee", L2, 480, "#C7D2FE", "#F5F7FF")
lane("lane3", "Admin", L3, 480, "#FDE68A", "#FFFBEB")

# ---------- Authentication ----------
A, B, C = L1 + 40, L1 + 160, L1 + 290   # rows: login error / main / register
node("start", "Start", 80, B + 5, "start", 80, 50)
node("login", "01 Login\n(email + password)", 200, B, "page")
dec("dValid", "Credentials\nvalid?", 420, B - 15)
node("loginErr", "Show error\n\"Invalid email or password\"", 400, A, "err", 180, 56)
dec("dRole", "Role?", 660, B - 15)
node("register", "01b Register\n(name, email, password)", 200, C, "page")
dec("dRegValid", "Valid & email\nnot taken?", 420, C - 15)
node("regErr", "Show field errors\n(FR-AUTH-002)", 405, C + 105, "err", 170, 50)
node("regOk", "Create account\nrole = Employee\n(FR-AUTH-001)", 645, C, "ok", 170, 60)

edge("e1", "start", "login")
edge("e2", "login", "dValid", "Sign in")
edge("e3", "dValid", "loginErr", "No", EN, exit=(0.5, 0), entry=(0.5, 1))
edge("e4", "loginErr", "login", "retry", ED, exit=(0, 0.5), entry=(0.5, 0), pts=[(280, A + 28)])
edge("e5", "dValid", "dRole", "Yes", EY)
edge("e6", "login", "register", "No account? Create one", ED, exit=(0.5, 1), entry=(0.5, 0))
edge("e7", "register", "dRegValid", "Create account")
edge("e8", "dRegValid", "regErr", "No", EN)
edge("e9", "regErr", "register", "fix & resubmit", ED, exit=(0, 0.5), entry=(0.5, 1), pts=[(280, C + 130)])
edge("e10", "dRegValid", "regOk", "Yes", EY)
edge("e10b", "regOk", "dRole", "auto sign-in", E, exit=(0.5, 0), entry=(0.5, 1))

node("guardNote",
     "Route / API guard (ทุกหน้าหลัง Login)\n"
     "• ไม่มี token หรือหมดอายุ → กลับ 01 Login (401)\n"
     "• Role ไม่มีสิทธิ์ → หน้า 403 Forbidden\n"
     "(FR-AUTH-005, FR-AUTH-006)", 1160, A + 20, "note", 340, 100)
node("logoutNote",
     "Logout (FR-AUTH-004)\nกดจากเมนูผู้ใช้ได้ทุกหน้า → ลบ session/token → 01 Login", 1540, A + 20, "note", 340, 70)

# ---------- Employee ----------
y2 = L2 + 70
node("rooms", "02 Rooms\nlist + search / filter\n(FR-ROOM-002, 006)", 120, y2, "page", 170, 70)
node("book", "03 Book a Room\nroom detail + day schedule\n(FR-ROOM-003)", 340, y2, "page", 180, 70)
node("pick", "Select date & time\n(booked slots disabled)", 570, y2 + 5, "act", 170, 60)
node("form", "Fill meeting title,\nattendees", 790, y2 + 5, "act", 160, 60)
dec("dConflict", "Overlaps an\nexisting booking?\n(checked on server)", 1010, y2 - 10)
node("conflict", "Show conflict alert\n(FR-BOOK-002)", 995, y2 + 150, "err", 170, 60)
node("created", "Booking created\nstatus = Upcoming\n(FR-BOOK-001)", 1220, y2 + 5, "ok", 170, 60)
node("my", "04 My Bookings\nUpcoming / Past / Cancelled\n(FR-BOOK-006, 007)", 1440, y2, "page", 190, 70)
dec("dAction", "Action?", 1680, y2 - 10)
node("cancelDlg", "05 Cancel dialog\n\"Cancel this booking?\"", 1880, y2 + 150, "dlg", 180, 60)
dec("dConfirm", "Confirm?", 2120, y2 + 135)
node("cancelled", "Status = Cancelled\nslot released\n(FR-BOOK-005)", 2320, y2 + 150, "ok", 170, 60)
node("editNote",
     "Edit (FR-BOOK-004)\nเปิด 03 พร้อมข้อมูลเดิม → เช็กเวลาชนอีกครั้ง\nแก้ไข/ยกเลิกได้เฉพาะการจองของตัวเองที่ยังไม่ถึงเวลา (AUTHZ-003)",
     1880, y2 - 20, "note", 380, 80)

edge("e20", "dRole", "rooms", "Employee", E, exit=(1, 0.5), entry=(0.5, 0), pts=[(880, B + 30), (880, L2 - 22), (205, L2 - 22)])
edge("e21", "rooms", "book", "Select room")
edge("e22", "book", "pick")
edge("e23", "pick", "form")
edge("e24", "form", "dConflict", "Confirm")
edge("e25", "dConflict", "conflict", "Yes", EN)
edge("e26", "conflict", "pick", "choose another time", ED, exit=(0, 0.5), entry=(0.5, 1), pts=[(655, y2 + 180)])
edge("e27", "dConflict", "created", "No", EY)
edge("e28", "created", "my")
edge("e29", "my", "dAction")
edge("e30", "dAction", "cancelDlg", "Cancel", E, exit=(0.5, 1), entry=(0, 0.5), pts=[(1750, y2 + 180)])
edge("e31", "dAction", "pick", "Edit", ED, exit=(0.5, 0), entry=(0.5, 0), pts=[(1750, y2 - 40), (655, y2 - 40)])
edge("e32", "cancelDlg", "dConfirm")
edge("e33", "dConfirm", "cancelled", "Yes", EY)
edge("e34", "dConfirm", "my", "No — keep booking", EN, exit=(0.5, 1), entry=(0.25, 1), pts=[(2190, y2 + 290), (1487, y2 + 290)])
edge("e35", "cancelled", "my", "back to list", ED, exit=(0.5, 1), entry=(0.75, 1), pts=[(2405, y2 + 330), (1582, y2 + 330)])

# ---------- Admin ----------
y3 = L3 + 70
node("aRooms", "06 Manage Rooms\nroom table\n(FR-ROOM-002)", 120, y3, "page", 170, 70)
dec("dRoomAct", "Action?", 340, y3 - 10)
node("roomForm", "07 Add / Edit Room dialog\nname, floor, capacity, facilities", 540, y3 + 5, "dlg", 200, 60)
dec("dRoomValid", "Valid &\nname unique?", 790, y3 - 10)
node("roomErr", "Show field errors", 780, y3 + 140, "err", 160, 50)
node("roomSaved", "Room saved\n(FR-ROOM-001, 004)", 1000, y3 + 5, "ok", 160, 60)
node("delConfirm", "Confirm delete", 540, y3 + 270, "dlg", 160, 50)
dec("dFuture", "Has upcoming\nbookings?", 780, y3 + 250)
node("inactive", "Set Inactive\n(keep booking history)", 1000, y3 + 265, "ok", 170, 60)
node("deleted", "Room deleted\n(FR-ROOM-005)", 1000, y3 + 360, "ok", 170, 50)

node("allB", "08 All Bookings\nstats + filter by room / date / status\n(FR-BOOK-003)", 1300, y3, "page", 220, 70)
node("bDetail", "View booking details", 1570, y3 + 5, "act", 160, 60)
node("adminNote",
     "Open question (User Roles §Open Questions)\nAdmin แก้ไข/ยกเลิกการจองของคนอื่นได้ไหม?\nตาราง Permission ระบุว่า ✓ → ถ้ายืนยัน ให้เพิ่ม\nปุ่ม Edit / Cancel ในหน้า 08 แล้วใช้ flow เดียวกับ 04–05",
     1800, y3 - 10, "note", 380, 100)
node("adminAlso", "Admin ใช้หน้า 02–05 ได้เหมือน Employee\n(เมนู Rooms / My Bookings)", 1300, y3 + 180, "note", 320, 60)

edge("e40", "dRole", "aRooms", "Admin", E, exit=(0.5, 0), entry=(0.5, 0), pts=[(730, L1 + 18), (2620, L1 + 18), (2620, L3 - 25), (205, L3 - 25)])
edge("e41", "aRooms", "dRoomAct")
edge("e42", "dRoomAct", "roomForm", "Add / Edit")
edge("e43", "roomForm", "dRoomValid", "Save")
edge("e44", "dRoomValid", "roomErr", "No", EN)
edge("e45", "roomErr", "roomForm", "fix", ED, exit=(0, 0.5), entry=(0.5, 1), pts=[(640, y3 + 165)])
edge("e46", "dRoomValid", "roomSaved", "Yes", EY)
edge("e47", "roomSaved", "aRooms", "refresh table", ED, exit=(0.5, 0), entry=(0.5, 0), pts=[(1080, y3 - 40), (205, y3 - 40)])
edge("e48", "dRoomAct", "delConfirm", "Delete", E, exit=(0.5, 1), entry=(0, 0.5), pts=[(410, y3 + 295)])
edge("e49", "delConfirm", "dFuture", "Confirm")
edge("e50", "dFuture", "inactive", "Yes", EY)
edge("e51", "dFuture", "deleted", "No", EN, exit=(0.5, 1), entry=(0, 0.5), pts=[(850, y3 + 385)])
edge("e52", "aRooms", "allB", "nav: All Bookings", ED, exit=(0.5, 1), entry=(0.5, 1), pts=[(205, y3 + 440), (1410, y3 + 440)])
edge("e53", "allB", "bDetail")

# ---------- Legend ----------
lx, ly = 20, 1690
node("lgT", "Legend", lx, ly, "title", 200, 30)
items = [("page", "หน้าจอ (ตรงกับ Figma)"), ("dlg", "Dialog / Bottom sheet"), ("act", "การกระทำของผู้ใช้"),
         ("dec", "จุดตัดสินใจ"), ("ok", "ผลลัพธ์สำเร็จ"), ("err", "Error / แจ้งเตือน"), ("note", "หมายเหตุ / กฎ")]
for i, (k, t) in enumerate(items):
    w, h = (60, 40) if k != "dec" else (60, 40)
    node(f"lg{i}", "", lx + i * 230, ly + 40, k, w, h)
    node(f"lgt{i}", t, lx + i * 230 + 70, ly + 40, "sub", 150, 40)
node("lgE", "เส้นทึบ = flow หลัก · เส้นประ = ย้อนกลับ/นำทาง · เขียว = Yes · แดง = No", lx, ly + 95, "sub", 900, 24)

xml = ('<mxfile host="app.diagrams.net" type="device">'
       '<diagram id="user-flow" name="User Flow">'
       '<mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="2680" pageHeight="1840" math="0" shadow="0">'
       '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
with open(out, "w", encoding="utf-8") as f:
    f.write(xml)
print("cells", len(cells))
