# ConnectHire system design

## Architecture

```text
Browser / React + Vite
        │ HTTPS + JWT
        ▼
Load balancer / API gateway
        │
        ▼
Stateless Express API ─────► Redis cache / rate limits
        │          │
        │          └───────► Search index (Elasticsearch)
        ▼
MongoDB replica set ───────► Change stream / event bus
        │                           │
        └───────────────────────────┴──► Recommendation workers
                                             │
                                             ▼
                                      Ranked candidate sets
```

The submitted implementation runs as a modular monolith: it is easier to develop, test, and present while preserving clean boundaries between authentication, jobs, applications, connections, and recommendations. Those modules can later become independently deployed services.

## Core data model

- `User`: identity, role, professional profile, skills, preferences, and denormalized accepted connection ids.
- `Job`: recruiter-owned role, indexed searchable fields, salary, experience, work mode, and lifecycle status.
- `Application`: unique candidate/job edge with recruiter-controlled state.
- `Connection`: directed request that becomes an accepted undirected relationship.

Compound indexes enforce important invariants: a candidate can apply once to a job and one directed request exists per sender/receiver pair. Foreign references preserve flexible MongoDB documents without duplicating mutable profile data.

## Request flows

### Ranked job search

1. The client sends keyword and structured filters.
2. The API validates and normalizes the query.
3. The search tier retrieves candidates using inverted indexes and facets.
4. A re-ranker combines text relevance, skill match, location, experience, preference, and recency.
5. Results use cursor pagination in production to avoid deep offset cost.

### Job recommendation

1. Candidate skills and preferences become a lightweight feature vector.
2. Active jobs form the candidate pool; in production this pool is precomputed offline.
3. A transparent weighted scorer produces match percentage and matching skills.
4. At scale, collaborative and embedding models generate candidates; an online model re-ranks them.
5. Click, save, apply, dismiss, and hire events feed evaluation and retraining.

### Connection request

1. A protected endpoint creates the pending directed edge.
2. Only the receiver can accept it.
3. Acceptance updates both users with an idempotent `$addToSet` operation.
4. An event projects accepted edges into a graph store for second-degree recommendations.

## Scalability and reliability

- Express nodes are stateless and horizontally scalable behind a load balancer.
- MongoDB uses a replica set for availability and read replicas for analytics. High-volume collections can shard by hashed user or job id.
- Redis caches hot job detail/search responses, counters, sessions/revocation, and rate-limit state.
- Images and résumés use object storage plus a CDN; the database stores only URLs and metadata.
- Queues move email, search indexing, analytics, graph projection, and recommendation computation off the request path.
- Idempotency keys protect application submission. Transactions can couple connection acceptance and both profile updates.
- Metrics cover p50/p95/p99 latency, error rate, search zero-result rate, apply conversion, and recommendation quality.

## Viva talking points

1. **Why Elasticsearch?** Inverted indexes, BM25 relevance, typo tolerance, synonyms, autocomplete, and faceted filters outperform database regex as volume grows.
2. **Why a graph database?** Relationship traversal is its native operation. “People you may know” is a two-hop neighborhood query rather than repeated joins.
3. **Why JWT?** Stateless validation scales across API nodes. Short expiry plus refresh-token rotation and revocation is the production extension.
4. **Why RBAC in middleware?** One auditable policy boundary prevents controllers from reimplementing authorization inconsistently.
5. **How is relevance calculated?** Candidate generation narrows the corpus; re-ranking combines skill, text, location, experience, preferences, and recency.
6. **How do recommendations scale?** Compute embeddings/features offline, publish candidates to a fast store, and perform a small online re-rank per request.
7. **How do you avoid duplicate applications?** A unique compound database index is the final concurrency-safe guard.
8. **Why a modular monolith first?** It minimizes operational complexity for a university build without blocking service extraction later.

## Production hardening roadmap

- Request validation with Zod/Joi, refresh token rotation, email verification, MFA for admins, audit logs, CSRF protection if cookies are adopted, and per-route rate limits.
- S3-compatible uploads with virus scanning and signed URLs.
- OpenAPI contract, integration tests, CI, container images, IaC, secrets management, backups, and disaster-recovery drills.
- Privacy controls, account export/deletion, retention policies, accessibility audit, and bias/fairness review for ranking models.
