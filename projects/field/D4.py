"""Vietnamese → constrained intent → PostgreSQL with RLS → verified totals and SVG."""
import secrets
import re
from html import escape
import psycopg
from decide import choose

SQL = """
SELECT o.category, SUM(o.amount)
FROM orders o
WHERE o.city=%s AND EXISTS (
    SELECT 1 FROM events e WHERE e.tenant=o.tenant AND e.oid=o.oid AND e.status='paid'
)
GROUP BY o.category ORDER BY o.category
"""


def run(out,db):
    secret = secrets.token_hex(16)
    with psycopg.connect(**db) as admin:
        admin.execute("""
            CREATE TABLE orders(tenant text, oid integer, city text, category text,
                                amount integer, PRIMARY KEY(tenant,oid));
            INSERT INTO orders VALUES ('sen',1,'HCM','Gear',90),('sen',2,'HCM','Gear',90),
             ('sen',3,'HCM','Book',60),('mai',1,'HCM','Gear',500),
             ('sen',4,'Hue','Gift',30),('sen',5,'HCM','Gift',100);
            CREATE TABLE events(tenant text,oid integer,status text);
            INSERT INTO events VALUES ('sen',1,'paid'),('sen',1,'paid'),('sen',2,'paid'),
             ('sen',3,'paid'),('mai',1,'paid'),('sen',4,'paid'),('mai',5,'paid');
            ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
            ALTER TABLE events ENABLE ROW LEVEL SECURITY;
            CREATE POLICY visible_order ON orders FOR SELECT USING (tenant=current_user);
            CREATE POLICY visible_event ON events FOR SELECT USING (tenant=current_user);
        """)
        admin.execute("CREATE ROLE sen LOGIN PASSWORD '"+secret+"'")
        admin.execute("GRANT SELECT ON orders,events TO sen")
    cases = [("Tổng giá trị đơn đã thanh toán theo ngành hàng tại HCM","HCM"),
             ("Tại Hue, giá trị đã thanh toán của từng nhóm hàng?","Hue"),
             ("Vì sao khách nghỉ mua? Không yêu cầu số tiền.","review"),
             ("Tổng tiền đã thanh toán theo ngành hàng ở Huế.","Hue"),
             ("So sánh số tiền đã thanh toán tại Huế và HCM.","review"),
             ("Cho biết tồn kho tại HCM.","review")]
    expected = {"HCM":[("Book",60),("Gear",180)],"Hue":[("Gift",30)]}
    decisions = []
    with psycopg.connect(**{**db,"user":"sen","password":secret}) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '2s'")
        assert conn.execute("SELECT DISTINCT tenant FROM orders").fetchall()==[("sen",)]
        assert conn.execute("SELECT DISTINCT tenant FROM events").fetchall()==[("sen",)]
        assert not conn.execute("SELECT has_table_privilege('orders','INSERT')").fetchone()[0]
        wrong = conn.execute("""SELECT SUM(amount) FROM orders o JOIN events e USING(tenant,oid)
                                WHERE city='HCM' AND status='paid'""").fetchone()[0]
        assert wrong==330
        for text,gold in cases:
            # Predict metric; resolve the city from typed catalog entries rather than an LLM guess.
            metric = choose("PAID means total value of orders already paid (đã thanh toán). "
                            "For inventory, explanations or anything else return OTHER.",
                            {"examples":[["Giá trị đã thanh toán theo nhóm?", "PAID"],
                                         ["Tồn kho theo mặt hàng?", "OTHER"],
                                         ["Do đâu doanh thu thay đổi?", "OTHER"]],
                             "question":text},["PAID","OTHER"])
            words = set(re.findall(r"\w+", text.casefold()))
            aliases = {"hcm":"HCM","hue":"Hue","huế":"Hue"}
            scope = {v for k,v in aliases.items() if k in words}
            admissible = len(scope)==1 and "đã thanh toán" in text.casefold()
            proposal = next(iter(scope)) if admissible and metric=="PAID" else "review"
            rows = conn.execute(SQL,(proposal,)).fetchall() if proposal!="review" else []
            if proposal!="review":
                assert proposal==gold and rows==expected[gold]
            decisions.append(dict(metric=metric,route=proposal,expected=gold,rows=rows))
        # Human-confirmed parameterized control for checking query semantics, independent of NLU.
        control = conn.execute(SQL,("HCM",)).fetchall()
        assert control==expected["HCM"]
        assert any(d["rows"] for d in decisions),decisions
    bars = []
    chart = next(d for d in decisions if d["rows"])
    for i,(name,value) in enumerate(chart["rows"]):
        y = 40+i*48
        bars.append(f'<text x="10" y="{y}">{escape(name)}</text>'
                    f'<rect x="72" y="{y-18}" width="{value}" height="22" fill="#6241df"/>'
                    f'<text x="{value+80}" y="{y}">{value} VND</text>')
    (out/"D4.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="380" height="120">'
                              '<rect width="100%" height="100%" fill="white"/>'+"".join(bars)+'</svg>')
    return dict(rls=True,chart_city=chart["route"],bad_join=wrong,correct_total=sum(row[1] for row in control),decisions=decisions)
