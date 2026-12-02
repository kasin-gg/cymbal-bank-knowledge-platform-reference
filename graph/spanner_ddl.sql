-- Cymbal Bank Enterprise Knowledge Platform
-- Spanner Property Graph Schema (ISO Graph Query Language / GQL)
--
-- Purpose:
--   Models the 5-hop dependency chain from a Regulatory Authority down through
--   mandates, banking products, governed knowledge files, and downstream AI
--   agents, customer portals, and application interfaces (APIs).
--
-- Why a Property Graph here?
--   When a regulator updates a rule, a single multi-hop traversal identifies
--   every affected product, document, AI agent, portal, and API in seconds.
--   Use a graph for multi-hop impact tracing and cross-department conflict
--   detection -- not for simple keyword or semantic document search.

-- 1. NODE TABLES -------------------------------------------------------------

CREATE TABLE RegulatoryAuthority (
  authority_id STRING(64) NOT NULL,
  name         STRING(256) NOT NULL,
  jurisdiction STRING(64) NOT NULL,
) PRIMARY KEY (authority_id);

CREATE TABLE RegulatoryMandate (
  mandate_id     STRING(64) NOT NULL,
  title          STRING(256) NOT NULL,
  effective_date DATE NOT NULL,
  status         STRING(32) NOT NULL,
) PRIMARY KEY (mandate_id);

CREATE TABLE BankingProduct (
  product_id   STRING(64) NOT NULL,
  name         STRING(256) NOT NULL,
  department   STRING(128) NOT NULL,
  status       STRING(32) NOT NULL,
) PRIMARY KEY (product_id);

CREATE TABLE KnowledgeAsset (
  asset_id      STRING(128) NOT NULL,
  okf_path      STRING(256) NOT NULL,
  title         STRING(256) NOT NULL,
  asset_type    STRING(64) NOT NULL,
  status        STRING(32) NOT NULL,
  stale_after   DATE,
  audience      STRING(32) NOT NULL,
  superseded_by STRING(256),
) PRIMARY KEY (asset_id);

CREATE TABLE DownstreamSurface (
  surface_id    STRING(64) NOT NULL,
  name          STRING(256) NOT NULL,
  surface_type  STRING(64) NOT NULL, -- 'AI_AGENT', 'PORTAL', 'API'
  owner_team    STRING(128) NOT NULL,
  status        STRING(32) NOT NULL,
) PRIMARY KEY (surface_id);

-- 2. EDGE TABLES -------------------------------------------------------------

CREATE TABLE AuthorityIssuesMandate (
  authority_id STRING(64) NOT NULL,
  mandate_id   STRING(64) NOT NULL,
  issued_date  DATE NOT NULL,
  FOREIGN KEY (authority_id) REFERENCES RegulatoryAuthority (authority_id),
  FOREIGN KEY (mandate_id)   REFERENCES RegulatoryMandate (mandate_id),
) PRIMARY KEY (authority_id, mandate_id);

CREATE TABLE MandateGovernsProduct (
  mandate_id STRING(64) NOT NULL,
  product_id STRING(64) NOT NULL,
  FOREIGN KEY (mandate_id) REFERENCES RegulatoryMandate (mandate_id),
  FOREIGN KEY (product_id) REFERENCES BankingProduct (product_id),
) PRIMARY KEY (mandate_id, product_id);

CREATE TABLE ProductDocumentedByAsset (
  product_id STRING(64) NOT NULL,
  asset_id   STRING(128) NOT NULL,
  FOREIGN KEY (product_id) REFERENCES BankingProduct (product_id),
  FOREIGN KEY (asset_id)   REFERENCES KnowledgeAsset (asset_id),
) PRIMARY KEY (product_id, asset_id);

CREATE TABLE SurfaceConsumesAsset (
  surface_id STRING(64) NOT NULL,
  asset_id   STRING(128) NOT NULL,
  FOREIGN KEY (surface_id) REFERENCES DownstreamSurface (surface_id),
  FOREIGN KEY (asset_id)   REFERENCES KnowledgeAsset (asset_id),
) PRIMARY KEY (surface_id, asset_id);

CREATE TABLE SurfaceDependsOnSurface (
  caller_surface_id STRING(64) NOT NULL,
  target_surface_id STRING(64) NOT NULL,
  dependency_type   STRING(64) NOT NULL, -- 'CALLS', 'SUPERSEDES'
  FOREIGN KEY (caller_surface_id) REFERENCES DownstreamSurface (surface_id),
  FOREIGN KEY (target_surface_id) REFERENCES DownstreamSurface (surface_id),
) PRIMARY KEY (caller_surface_id, target_surface_id);

CREATE TABLE AssetConflictsWithAsset (
  asset_id_a    STRING(128) NOT NULL,
  asset_id_b    STRING(128) NOT NULL,
  conflict_note STRING(512) NOT NULL,
  FOREIGN KEY (asset_id_a) REFERENCES KnowledgeAsset (asset_id),
  FOREIGN KEY (asset_id_b) REFERENCES KnowledgeAsset (asset_id),
) PRIMARY KEY (asset_id_a, asset_id_b);

-- 3. PROPERTY GRAPH DEFINITION -----------------------------------------------

CREATE PROPERTY GRAPH CymbalKnowledgeGraph
  NODE TABLES (
    RegulatoryAuthority,
    RegulatoryMandate,
    BankingProduct,
    KnowledgeAsset,
    DownstreamSurface
  )
  EDGE TABLES (
    AuthorityIssuesMandate
      SOURCE KEY (authority_id) REFERENCES RegulatoryAuthority (authority_id)
      DESTINATION KEY (mandate_id) REFERENCES RegulatoryMandate (mandate_id)
      LABEL ISSUES,
    MandateGovernsProduct
      SOURCE KEY (mandate_id) REFERENCES RegulatoryMandate (mandate_id)
      DESTINATION KEY (product_id) REFERENCES BankingProduct (product_id)
      LABEL GOVERNS,
    ProductDocumentedByAsset
      SOURCE KEY (product_id) REFERENCES BankingProduct (product_id)
      DESTINATION KEY (asset_id) REFERENCES KnowledgeAsset (asset_id)
      LABEL DOCUMENTED_BY,
    SurfaceConsumesAsset
      SOURCE KEY (surface_id) REFERENCES DownstreamSurface (surface_id)
      DESTINATION KEY (asset_id) REFERENCES KnowledgeAsset (asset_id)
      LABEL CONSUMES,
    SurfaceDependsOnSurface
      SOURCE KEY (caller_surface_id) REFERENCES DownstreamSurface (surface_id)
      DESTINATION KEY (target_surface_id) REFERENCES DownstreamSurface (surface_id)
      LABEL DEPENDS_ON,
    AssetConflictsWithAsset
      SOURCE KEY (asset_id_a) REFERENCES KnowledgeAsset (asset_id)
      DESTINATION KEY (asset_id_b) REFERENCES KnowledgeAsset (asset_id)
      LABEL CONFLICTS_WITH
  );
