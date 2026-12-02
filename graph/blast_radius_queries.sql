-- Cymbal Bank Enterprise Knowledge Platform
-- Example Spanner Graph Queries (ISO Graph Query Language / GQL)

-- ============================================================================
-- QUERY 1: 5-Hop Regulatory Blast-Radius Analysis
-- Question: "When the Federal Banking Standards Authority updates rule
--           REG-CB-RL-2026, which products, governed knowledge files,
--           AI agents, portals, and downstream APIs must be updated?"
-- ============================================================================
GRAPH CymbalKnowledgeGraph
MATCH (authority:RegulatoryAuthority {authority_id: 'CENTRAL-BANK'})
      -[:ISSUES]->(mandate:RegulatoryMandate {mandate_id: 'REG-CB-RL-2026'})
      -[:GOVERNS]->(product:BankingProduct)
      -[:DOCUMENTED_BY]->(asset:KnowledgeAsset)
      <-[:CONSUMES]-(surface:DownstreamSurface)
OPTIONAL MATCH (surface)-[dep:DEPENDS_ON]->(downstream:DownstreamSurface)
RETURN
  authority.name          AS regulator,
  mandate.mandate_id      AS mandate,
  product.name            AS product,
  asset.okf_path          AS knowledge_file,
  asset.status            AS asset_status,
  surface.name            AS direct_consumer,
  surface.surface_type    AS consumer_type,
  dep.dependency_type     AS downstream_link,
  downstream.name         AS downstream_system
ORDER BY product.name, asset.okf_path, surface.name;

-- ============================================================================
-- QUERY 2: Deprecated API Dependency Audit
-- Question: "Which portals or AI agents still call a deprecated API, and what
--           is the replacement API they should migrate to?"
-- ============================================================================
GRAPH CymbalKnowledgeGraph
MATCH (caller:DownstreamSurface)-[:DEPENDS_ON {dependency_type: 'CALLS'}]->(old_api:DownstreamSurface {status: 'deprecated'})
OPTIONAL MATCH (new_api:DownstreamSurface)-[:DEPENDS_ON {dependency_type: 'SUPERSEDES'}]->(old_api)
RETURN
  caller.name      AS affected_portal_or_agent,
  caller.owner_team AS owner_team,
  old_api.name     AS deprecated_api,
  new_api.name     AS replacement_api;

-- ============================================================================
-- QUERY 3: Cross-Department Pre-Publish Conflict Check
-- Question: "Before publishing a new campaign or policy update, does it
--           conflict with any active product document across other teams?"
-- ============================================================================
GRAPH CymbalKnowledgeGraph
MATCH (incoming:KnowledgeAsset)-[c:CONFLICTS_WITH]->(existing:KnowledgeAsset)
OPTIONAL MATCH (product:BankingProduct)-[:DOCUMENTED_BY]->(existing)
RETURN
  incoming.okf_path AS incoming_document,
  incoming.status   AS incoming_status,
  existing.okf_path AS conflicting_document,
  product.department AS owning_department,
  c.conflict_note   AS conflict_explanation;
