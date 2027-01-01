"""Vietnamese → constrained intent → PostgreSQL with RLS → verified totals and SVG."""
import secrets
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
             ("Vì sao khách nghỉ mua? Không yêu cầu số tiền.","review")]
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
            city = choose("Return HCM or Hue for paid sales by city. If neither city appears, use review.",
                          text,["HCM","Hue","review"])
            # No raw SQL from the model. Bind only an explicitly mentioned city.
            scope = [c for c in expected if c in text.split() or c+',' in text.split()]
            actual = city if scope==[city] else "review"
            rows = conn.execute(SQL,(actual,)).fetchall() if actual!="review" else []
            if actual!="review":
                assert actual==gold and rows==expected[gold]
            decisions.append(dict(model=city,route=actual,expected=gold,rows=rows))
        # Also run a deterministic control independently of the model.
        control = conn.execute(SQL,("HCM",)).fetchall()
        assert control==expected["HCM"]
        assert any(d["rows"] for d in decisions),decisions
    bars = []
    for i,(name,value) in enumerate(control):
        y = 40+i*48
        bars.append(f'<text x="10" y="{y}">{escape(name)}</text>'
                    f'<rect x="72" y="{y-18}" width="{value}" height="22" fill="#6241df"/>'
                    f'<text x="{value+80}" y="{y}">{value} VND</text>')
    (out/"D4.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="380" height="120">'
                              '<rect width="100%" height="100%" fill="white"/>'+"".join(bars)+'</svg>')
    return dict(rls=True,bad_join=wrong,correct_total=sum(row[1] for row in control),decisions=decisions)
