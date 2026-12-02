-- Cymbal Bank Enterprise Knowledge Platform
-- Synthetic Seed Data for CymbalKnowledgeGraph (100% fictional USD data)

-- 1. Regulatory Authorities
INSERT INTO RegulatoryAuthority (authority_id, name, jurisdiction) VALUES
  ('CENTRAL-BANK', 'Federal Banking Standards Authority', 'US-Federal');

-- 2. Regulatory Mandates
INSERT INTO RegulatoryMandate (mandate_id, title, effective_date, status) VALUES
  ('REG-CB-RL-2026', 'Responsible Retail Lending Disclosure Rule (2026)', DATE '2026-01-01', 'active');

-- 3. Banking Products
INSERT INTO BankingProduct (product_id, name, department, status) VALUES
  ('CYMBAL-FLEX-LOAN', 'Cymbal Flex Personal Loan', 'Retail Lending', 'active'),
  ('CYMBAL-SMB-LOAN',  'Cymbal Small Business Micro-Loan', 'Small Business Banking', 'active');

-- 4. Governed Knowledge Assets (matching okf_bundle/)
INSERT INTO KnowledgeAsset (asset_id, okf_path, title, asset_type, status, stale_after, audience, superseded_by) VALUES
  ('OKF-FLEX-SALES',   'lending/cymbal-flex-loan-sales-sheet.md',    'Cymbal Flex Personal Loan — Standing Product Sales Sheet',       'reference',            'stable',     DATE '2027-06-30', 'public', NULL),
  ('OKF-AUTUMN-PROMO', 'lending/cymbal-autumn-bonus-2025.md',        'Cymbal Flex Loan Autumn Cash Bonus Campaign (Sep - Nov 2025)',   'campaign',             'deprecated', DATE '2025-11-30', 'public', 'lending/cymbal-flex-loan-sales-sheet.md'),
  ('OKF-CD-TAX',       'deposits/cymbal-cd-12m-tax.md',              '12-Month Certificate of Deposit — Withholding Tax Specification','Attested Computation', 'stable',     DATE '2027-06-30', 'public', NULL),
  ('OKF-POS-POLICY',   'channels/cymbal-pos-app-policy.md',          'Cymbal POS App — Lending Origination Boundary',                  'policy',               'stable',     DATE '2027-06-30', 'public', NULL),
  ('OKF-BRANCH-SOP',   'operations/cymbal-branch-escalation-sop.md', 'Branch Lending Exception & Escalation Procedure (Staff Only)',   'procedure',            'stable',     DATE '2027-06-30', 'staff',  NULL);

-- 5. Downstream Surfaces (AI Agents, Portals, APIs)
INSERT INTO DownstreamSurface (surface_id, name, surface_type, owner_team, status) VALUES
  ('AGENT-POS-ADVISOR',        'Cymbal POS AI Advisor',           'AI_AGENT', 'Digital Channels',    'active'),
  ('AGENT-MOBILE-LENDING',     'Cymbal Mobile Lending Assistant', 'AI_AGENT', 'Retail Lending Tech', 'active'),
  ('PORTAL-BRANCH-ORIGINATION','Branch Origination Portal',       'PORTAL',   'Branch Operations',   'active'),
  ('API-V1-LOAN-DISCLOSURE',   'Loan Disclosure API v1',          'API',      'Core Lending API',    'deprecated'),
  ('API-V2-LOAN-DISCLOSURE',   'Loan Disclosure API v2',          'API',      'Core Lending API',    'active');

-- 6. Relationships (Edges)
INSERT INTO AuthorityIssuesMandate (authority_id, mandate_id, issued_date) VALUES
  ('CENTRAL-BANK', 'REG-CB-RL-2026', DATE '2025-10-15');

INSERT INTO MandateGovernsProduct (mandate_id, product_id) VALUES
  ('REG-CB-RL-2026', 'CYMBAL-FLEX-LOAN'),
  ('REG-CB-RL-2026', 'CYMBAL-SMB-LOAN');

INSERT INTO ProductDocumentedByAsset (product_id, asset_id) VALUES
  ('CYMBAL-FLEX-LOAN', 'OKF-FLEX-SALES'),
  ('CYMBAL-FLEX-LOAN', 'OKF-AUTUMN-PROMO'),
  ('CYMBAL-FLEX-LOAN', 'OKF-BRANCH-SOP'),
  ('CYMBAL-SMB-LOAN',  'OKF-BRANCH-SOP');

INSERT INTO SurfaceConsumesAsset (surface_id, asset_id) VALUES
  ('AGENT-POS-ADVISOR',         'OKF-FLEX-SALES'),
  ('AGENT-POS-ADVISOR',         'OKF-POS-POLICY'),
  ('AGENT-MOBILE-LENDING',      'OKF-FLEX-SALES'),
  ('PORTAL-BRANCH-ORIGINATION', 'OKF-FLEX-SALES'),
  ('PORTAL-BRANCH-ORIGINATION', 'OKF-BRANCH-SOP');

INSERT INTO SurfaceDependsOnSurface (caller_surface_id, target_surface_id, dependency_type) VALUES
  ('PORTAL-BRANCH-ORIGINATION', 'API-V1-LOAN-DISCLOSURE', 'CALLS'),
  ('API-V2-LOAN-DISCLOSURE',    'API-V1-LOAN-DISCLOSURE', 'SUPERSEDES');

INSERT INTO AssetConflictsWithAsset (asset_id_a, asset_id_b, conflict_note) VALUES
  ('OKF-AUTUMN-PROMO', 'OKF-FLEX-SALES', 'Promotional 5.49% APR expired on 2025-11-30 and must not override standard 9.50%–12.90% APR terms.');
