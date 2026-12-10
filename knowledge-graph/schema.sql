PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS belief_nodes(
 id TEXT PRIMARY KEY, type TEXT NOT NULL, title TEXT NOT NULL,
 dataset TEXT NOT NULL, revision INTEGER NOT NULL CHECK(revision>0), payload TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS belief_node_type ON belief_nodes(type);
CREATE TABLE IF NOT EXISTS belief_edges(
 id TEXT PRIMARY KEY, subject TEXT NOT NULL REFERENCES belief_nodes(id),
 relation TEXT NOT NULL, object TEXT NOT NULL REFERENCES belief_nodes(id),
 classification TEXT NOT NULL, revision INTEGER NOT NULL CHECK(revision>0),
 payload TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS belief_edge_subject ON belief_edges(subject,relation);
CREATE INDEX IF NOT EXISTS belief_edge_object ON belief_edges(object,relation);
