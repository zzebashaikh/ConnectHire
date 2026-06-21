# ConnectHire

ConnectHire is a polished MERN professional networking and recruitment portal built as a university-level system-design project. It includes candidate, recruiter, and administrator experiences; ranked job search; explainable skill matching; connection graphs; dashboards; JWT authentication; and role-based authorization.

## Quick start

```bash
npm run install:all
cp server/.env.example server/.env
npm run dev
```

Open `http://localhost:5173`. The frontend contains realistic demonstration data and is fully explorable if MongoDB is not running. To enable persistence, start MongoDB and run:

```bash
npm run seed --prefix server
```

Seeded accounts all use `Demo@123`:

- `candidate@connecthire.dev`
- `recruiter@connecthire.dev`
- `admin@connecthire.dev`

## Main capabilities

- Candidate: profile, skills, experience, job search, filters, explainable recommendations, applications, and professional network.
- Recruiter: job management, applicant pipeline, shortlisting, and hiring analytics.
- Admin: user/job moderation, platform statistics, and service health.
- Product polish: responsive layouts, dark mode, loading and empty states, saved jobs, pagination-ready APIs, charts, and toast feedback.

## API summary

| Area | Endpoints |
|---|---|
| Auth | `POST /api/auth/register`, `POST /api/auth/login` |
| Users | `GET/PUT /api/users/profile`, `GET /api/users` (admin) |
| Jobs | `GET/POST /api/jobs`, `GET/PUT/DELETE /api/jobs/:id` |
| Applications | `POST/GET /api/applications`, `PATCH /api/applications/:id/status` |
| Connections | `POST/GET /api/connections`, `PATCH /api/connections/:id/accept` |
| Recommendations | `GET /api/recommendations` |

## Search and recommendation design

MongoDB text indexes support the project implementation. Query filters cover keyword, location, skills, work mode, salary, and experience. At larger scale, job changes would be published through an event stream to Elasticsearch/OpenSearch; denormalized documents would enable fuzzy matching, facets, autocomplete, synonyms, and BM25 ranking.

The recommendation endpoint retrieves a bounded candidate set and calculates an explainable weighted score:

```text
score = skill overlap × 75% + location fit × 15% + recency × 10%
```

Production evolution would add behavioral signals, embeddings, collaborative filtering, offline feature pipelines, online re-ranking, and A/B evaluation while retaining an explanation layer.

## Professional graph

MongoDB stores connection edges for this achievable version. A connection contains sender, receiver, and status. Mutual-connection discovery can be computed with aggregation for small datasets. At scale, accepted edges would also be projected into a graph database such as Neo4j, enabling efficient traversals for second-degree connections, shortest paths, and community discovery.

## Security

- Passwords use bcrypt with cost factor 12.
- JWTs contain only user id and role and expire after seven days.
- Middleware separates authentication from role authorization.
- Admin registration is blocked through the public endpoint.
- Helmet, CORS, input limits, unique indexes, and ownership checks protect the API boundary.

See [SYSTEM_DESIGN.md](./SYSTEM_DESIGN.md) for architecture, scaling, data flow, and viva notes.
