BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT extversion FROM pg_extension WHERE extname = 'vector';
CREATE TEMP TABLE policy_chunks (
    id text PRIMARY KEY,
    tenant_id text NOT NULL,
    embedding vector(2) NOT NULL
) ON COMMIT DROP;
INSERT INTO pg_temp.policy_chunks VALUES
    ('A','sen','[3,1]'), ('B','sen','[1,1]'), ('C','sen','[2,1]'),
    ('D','sen','[1,2]'), ('X','may','[10,1]'), ('Y','may','[5,1]');
CREATE INDEX ON pg_temp.policy_chunks USING hnsw (embedding vector_cosine_ops);
ANALYZE pg_temp.policy_chunks;

SELECT id, embedding <=> '[1,0]' AS distance
FROM pg_temp.policy_chunks
WHERE tenant_id = 'sen'
ORDER BY embedding <=> '[1,0]'
LIMIT 3;

SET LOCAL enable_indexscan = off;
SELECT id, embedding <=> '[1,0]' AS distance
FROM pg_temp.policy_chunks
WHERE tenant_id = 'sen'
ORDER BY embedding <=> '[1,0]'
LIMIT 3;
ROLLBACK;
