"""Graph retrieval with scoped evidence, real embeddings and constrained generation."""
from neo4j import GraphDatabase
from models import embed
from decide import choose

DOCS = [
    ("sen","buyer","S1","Nhà cung cấp Sao Bắc giao linh kiện M8.","Sao Bắc","M8","SUPPLIES"),
    ("sen","ops","S2","Linh kiện M8 được dùng ở dây chuyền Đỏ.","M8","Đỏ","USES"),
    ("sen","ops","S3","Linh kiện M80 được dùng ở dây chuyền Xanh.","M80","Xanh","USES"),
    ("mai","buyer","M1","Nhà cung cấp Sao Bắc giao linh kiện M8.","Sao Bắc","M8","SUPPLIES"),
    ("mai","ops","M2","Linh kiện M8 được dùng ở dây chuyền Vàng.","M8","Vàng","USES")]
QUESTION = "Nếu Sao Bắc ngừng giao hàng thì dây chuyền nào bị ảnh hưởng?"


def run(out,neo):
    port,password = neo
    vectors = embed([row[3] for row in DOCS],documents=True)
    q = embed([QUESTION])[0]
    with GraphDatabase.driver(f"bolt://127.0.0.1:{port}",auth=("neo4j",password)) as graph:
        def query(statement,**args):
            records,_,_ = graph.execute_query(statement,parameters_=args,database_="neo4j")
            return [dict(r) for r in records]
        for (org,role,key,body,a,b,kind),vector in zip(DOCS,vectors):
            # kind is a fixed fixture constant, never supplied by a model.
            query("""
              MERGE (x:Entity {org:$org, name:$a})
              MERGE (y:Entity {org:$org, name:$b})
              CREATE (d:Source {key:$key, role:$role, org:$org, body:$body, active:true, embedding:$v})
              CREATE (d)-[:ABOUT]->(x)
              CREATE (x)-[:%s {source:$key}]->(y)""" % kind,
              org=org,a=a,b=b,key=key,body=body,role=role,v=vector)
        def retrieve(roles):
            # Exact cosine over visible documents to avoid losing neighbors to a post-filter.
            return query("""
              MATCH (d:Source)-[:ABOUT]->(s:Entity)
              WHERE d.org=$org AND d.active AND d.role IN $roles AND s.org=$org
              WITH d,s,vector.similarity.cosine(d.embedding,$q) AS score
              ORDER BY score DESC LIMIT 3
              MATCH (s)-[e:SUPPLIES]->(p:Entity)-[f:USES]->(line:Entity)
              MATCH (other:Source {key:f.source})
              WHERE e.source=d.key AND other.org=$org AND other.active
                AND other.role IN $roles AND line.org=$org AND p.org=$org
              RETURN d.key AS a, other.key AS b, d.body AS first, other.body AS second,
                     line.name AS line, score ORDER BY score DESC""",
              org="sen",roles=roles,q=q)
        path = retrieve(["buyer","ops"])
        assert len(path)==1 and path[0]["line"]=="Đỏ"
        assert not retrieve(["buyer"]) and not retrieve(["ops"])
        selected = choose("Identify the affected line from the two facts. Choose unknown if insufficient.",
                          {"question":QUESTION,"facts":[path[0]["first"],path[0]["second"]]},
                          ["Đỏ","Xanh","unknown"])
        before = retrieve(["buyer","ops"])
        response = selected if before==path and selected==path[0]["line"] else "review"
        query("MATCH (d:Source {key:'S2'}) SET d.active=false")
        assert not retrieve(["buyer","ops"])
        return dict(sources=[path[0]["a"],path[0]["b"]],similarity=round(path[0]["score"],4),
                    answer=response,proposal=selected,after_revocation="blocked",partial_roles="blocked")
