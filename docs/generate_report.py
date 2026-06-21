#!/usr/bin/env python3
"""Generate ConnectHire academic project documentation PDF."""

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle
from reportlab.graphics import renderPDF
from reportlab.platypus.flowables import Flowable

OUTPUT = "/Users/zebashaikh/Desktop/SystemDesign/ConnectHire_Project_Documentation.pdf"

PAGE_W, PAGE_H = A4
MARGIN = 2 * cm


class DiagramFlowable(Flowable):
    def __init__(self, drawing, width, height):
        Flowable.__init__(self)
        self.drawing = drawing
        self.width = width
        self.height = height

    def draw(self):
        renderPDF.draw(self.drawing, self.canv, 0, 0)


def build_architecture_diagram():
    d = Drawing(460, 280)
    boxes = [
        (180, 220, 100, 36, "Web Browser\n(React + Vite)", colors.HexColor("#dbeafe")),
        (180, 160, 100, 36, "REST API\n(Express.js)", colors.HexColor("#e0e7ff")),
        (40, 80, 90, 36, "MongoDB\n(Primary DB)", colors.HexColor("#d1fae5")),
        (185, 80, 90, 36, "JWT Auth\nLayer", colors.HexColor("#fef3c7")),
        (330, 80, 90, 36, "Search Index\n(Elasticsearch*)", colors.HexColor("#fce7f3")),
        (185, 20, 90, 36, "Graph Store\n(Neo4j*)", colors.HexColor("#f3e8ff")),
    ]
    for x, y, w, h, label, fill in boxes:
        d.add(Rect(x, y, w, h, fillColor=fill, strokeColor=colors.HexColor("#334155"), strokeWidth=1))
        lines = label.split("\n")
        for i, line in enumerate(lines):
            d.add(String(x + w / 2, y + h / 2 + 4 - i * 11, line, fontSize=8, textAnchor="middle", fillColor=colors.HexColor("#0f172a")))
    arrows = [(230, 220, 230, 196), (230, 160, 230, 116), (180, 178, 85, 116), (280, 178, 375, 116), (230, 80, 230, 56)]
    for x1, y1, x2, y2 in arrows:
        d.add(Line(x1, y1, x2, y2, strokeColor=colors.HexColor("#64748b"), strokeWidth=1.2))
    d.add(String(230, 5, "*Conceptual production-tier components", fontSize=7, textAnchor="middle", fillColor=colors.HexColor("#64748b")))
    return d


def build_er_diagram():
    d = Drawing(460, 220)
    entities = [
        (30, 120, "USER", ["_id", "name, email", "role, skills", "preferences", "connections[]"]),
        (140, 120, "JOB", ["_id", "title, company", "skillsRequired", "recruiterId", "status"]),
        (270, 120, "APPLICATION", ["_id", "candidateId", "jobId", "status", "appliedDate"]),
        (390, 120, "CONNECTION", ["_id", "sender", "receiver", "status"]),
    ]
    for x, y, title, fields in entities:
        d.add(Rect(x, y, 95, 18, fillColor=colors.HexColor("#0b5cff"), strokeColor=colors.HexColor("#0b5cff")))
        d.add(String(x + 47, y + 5, title, fontSize=8, textAnchor="middle", fillColor=colors.white))
        d.add(Rect(x, y - 52, 95, 52, fillColor=colors.white, strokeColor=colors.HexColor("#94a3b8")))
        for i, f in enumerate(fields):
            d.add(String(x + 4, y - 14 - i * 9, f, fontSize=6.5, fillColor=colors.HexColor("#334155")))
    rels = [
        (125, 134, 140, 134, "posts"),
        (235, 134, 270, 134, "receives"),
        (77, 120, 77, 90, "applies"),
        (365, 134, 390, 134, "links"),
        (125, 100, 390, 100, "connects"),
    ]
    for x1, y1, x2, y2, label in rels:
        d.add(Line(x1, y1, x2, y2, strokeColor=colors.HexColor("#64748b"), strokeWidth=1))
        d.add(String((x1 + x2) / 2, y1 - 8, label, fontSize=6, textAnchor="middle", fillColor=colors.HexColor("#475569")))
    return d


def build_recommendation_flow():
    d = Drawing(460, 100)
    steps = ["Candidate\nProfile", "Feature\nExtraction", "Job\nCandidate Pool", "Weighted\nScoring", "Ranked\nResults"]
    for i, label in enumerate(steps):
        x = 20 + i * 88
        d.add(Rect(x, 30, 72, 40, fillColor=colors.HexColor("#eff6ff"), strokeColor=colors.HexColor("#3b82f6")))
        for j, line in enumerate(label.split("\n")):
            d.add(String(x + 36, 52 - j * 11, line, fontSize=7, textAnchor="middle"))
        if i < len(steps) - 1:
            d.add(Line(x + 72, 50, x + 88, 50, strokeColor=colors.HexColor("#64748b"), strokeWidth=1.2))
    return d


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            if self._pageNumber > 1:
                self.setFont("Helvetica", 9)
                self.setFillColor(colors.HexColor("#64748b"))
                self.drawRightString(PAGE_W - MARGIN, 1.2 * cm, f"Page {self._pageNumber}")
                if self._pageNumber > 2:
                    self.drawString(MARGIN, 1.2 * cm, "ConnectHire: Professional Networking and Job Portal")
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)


def build_styles():
    base = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle("title", parent=base["Title"], fontSize=28, leading=34, alignment=TA_CENTER, spaceAfter=12, textColor=colors.HexColor("#0f172a"), fontName="Helvetica-Bold"),
        "subtitle": ParagraphStyle("subtitle", parent=base["Normal"], fontSize=14, leading=18, alignment=TA_CENTER, spaceAfter=8, textColor=colors.HexColor("#475569")),
        "cover_meta": ParagraphStyle("cover_meta", parent=base["Normal"], fontSize=12, leading=20, alignment=TA_CENTER, textColor=colors.HexColor("#334155")),
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontSize=18, leading=24, spaceBefore=18, spaceAfter=10, textColor=colors.HexColor("#0b5cff"), fontName="Helvetica-Bold"),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontSize=13, leading=18, spaceBefore=12, spaceAfter=6, textColor=colors.HexColor("#1e293b"), fontName="Helvetica-Bold"),
        "body": ParagraphStyle("body", parent=base["Normal"], fontSize=11, leading=16, alignment=TA_JUSTIFY, spaceAfter=8, textColor=colors.HexColor("#334155")),
        "bullet": ParagraphStyle("bullet", parent=base["Normal"], fontSize=11, leading=16, leftIndent=18, spaceAfter=4, textColor=colors.HexColor("#334155")),
        "toc": ParagraphStyle("toc", parent=base["Normal"], fontSize=11, leading=18, leftIndent=0, textColor=colors.HexColor("#334155")),
        "toc_section": ParagraphStyle("toc_section", parent=base["Normal"], fontSize=11, leading=18, leftIndent=12, textColor=colors.HexColor("#475569")),
    }
    return styles


def section(styles, title, paragraphs, bullets=None, subsections=None):
    story = [Paragraph(title, styles["h1"])]
    for p in paragraphs:
        story.append(Paragraph(p, styles["body"]))
    if bullets:
        for b in bullets:
            story.append(Paragraph(f"• {b}", styles["bullet"]))
    if subsections:
        for item in subsections:
            sub_title, sub_paras = item[0], item[1]
            sub_bullets = item[2] if len(item) > 2 else None
            story.append(Paragraph(sub_title, styles["h2"]))
            for p in sub_paras:
                story.append(Paragraph(p, styles["body"]))
            if sub_bullets:
                for b in sub_bullets:
                    story.append(Paragraph(f"• {b}", styles["bullet"]))
    story.append(Spacer(1, 6))
    return story


def main():
    styles = build_styles()
    story = []

    # Cover page
    story.append(Spacer(1, 3.5 * cm))
    story.append(Paragraph("ConnectHire", ParagraphStyle("brand", fontSize=16, alignment=TA_CENTER, textColor=colors.HexColor("#0b5cff"), fontName="Helvetica-Bold")))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("Professional Networking and Job Portal", styles["title"]))
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph("A System Design Project Report", styles["subtitle"]))
    story.append(Spacer(1, 2.5 * cm))
    cover_data = [
        ["Subject:", "System Design"],
        ["Student Name:", "Zeba Shaikh"],
        ["Roll Number:", "________________________"],
        ["University:", "ITM Skills University"],
        ["Academic Year:", "2025–2026"],
    ]
    t = Table(cover_data, colWidths=[4 * cm, 8 * cm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 12),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#64748b")),
        ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor("#0f172a")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(t)
    story.append(Spacer(1, 2 * cm))
    story.append(Paragraph("Submitted in partial fulfilment of the requirements for the course in System Design", styles["cover_meta"]))
    story.append(PageBreak())

    # Table of Contents
    story.append(Paragraph("Table of Contents", styles["h1"]))
    story.append(Spacer(1, 0.3 * cm))
    toc_items = [
        "1. Abstract",
        "2. Introduction",
        "3. Problem Statement",
        "4. Objectives",
        "5. Proposed Solution",
        "6. System Features",
        "7. System Architecture",
        "8. Technology Stack",
        "9. Database Design",
        "10. Authentication and Security",
        "11. Job Search System",
        "12. Recommendation System",
        "13. Professional Networking",
        "14. Search Ranking",
        "15. Scalability Concepts",
        "16. Advantages",
        "17. Limitations",
        "18. Future Enhancements",
        "19. Conclusion",
    ]
    for item in toc_items:
        story.append(Paragraph(item, styles["toc"]))
    story.append(PageBreak())

    # 1. Abstract
    story.extend(section(styles, "1. Abstract", [
        "ConnectHire is a web-based professional networking and recruitment platform designed to bridge the gap between job seekers and employers through intelligent job discovery, explainable recommendations, and structured professional relationships. The platform serves three distinct user roles—candidates, recruiters, and administrators—each with tailored workflows that support the complete hiring lifecycle from profile creation to applicant management.",
        "The system addresses fundamental challenges in modern recruitment: fragmented job listings, inefficient candidate–role matching, and the absence of integrated networking capabilities within traditional job portals. By combining a responsive single-page application frontend with a modular REST API backend and a document-oriented database, ConnectHire demonstrates how contemporary web technologies can deliver scalable, secure, and user-centric career platforms.",
        "This report presents the architectural rationale, feature design, data modelling decisions, and scalability considerations underlying ConnectHire, positioning it as both a functional demonstration system and a foundation for production-grade professional networking services.",
    ]))

    # 2. Introduction
    story.extend(section(styles, "2. Introduction", [
        "The global labour market has undergone a profound digital transformation. Professionals increasingly rely on online platforms to discover opportunities, build reputations, and cultivate networks that accelerate career growth. Traditional recruitment channels—classified advertisements, agency referrals, and in-person networking events—have largely been superseded by digital ecosystems that aggregate talent and opportunity at unprecedented scale.",
        "Despite this shift, significant friction remains. Job seekers navigate dozens of disconnected platforms, each with inconsistent search quality and limited visibility into how roles align with their skills. Recruiters face the inverse problem: high application volumes with low signal-to-noise ratios, making it difficult to identify qualified candidates efficiently. Meanwhile, the social dimension of career development—professional connections, mutual introductions, and community-driven opportunity discovery—often exists separately from job search tools.",
        "ConnectHire was developed to unify these concerns within a single, thoughtfully designed system. As a university-level system design project, it demonstrates how architectural patterns from industry-leading platforms—ranked search, skill-based recommendations, connection graphs, and role-based access control—can be implemented coherently using modern web technologies while remaining extensible toward production scale.",
    ], subsections=[
        ("2.1 Need for Professional Networking Platforms", [
            "Professional networking platforms serve as digital infrastructure for career mobility. They enable individuals to maintain persistent professional identities, signal competencies to potential employers, and access opportunities that would otherwise remain invisible within closed referral networks. For organisations, these platforms provide structured access to talent pools, reduce time-to-hire, and support employer branding in competitive labour markets.",
        ]),
        ("2.2 Problems Faced by Job Seekers and Recruiters", [
            "Job seekers commonly report difficulty finding roles that genuinely match their skills and preferences, limited transparency in how applications are evaluated, and insufficient tools for leveraging professional relationships during the search process. Recruiters, conversely, struggle with applicant overload, manual screening bottlenecks, and the inability to surface candidates whose qualifications align with role requirements before applications arrive.",
        ]),
        ("2.3 Motivation for System Development", [
            "ConnectHire was conceived to demonstrate an integrated approach to these challenges. Rather than treating job search, recommendations, and networking as isolated features, the platform models them as interconnected capabilities supported by shared user profiles, consistent data relationships, and a unified security model.",
        ]),
    ]))

    # 3. Problem Statement
    story.extend(section(styles, "3. Problem Statement", [
        "The recruitment ecosystem suffers from structural inefficiencies that diminish outcomes for all participants. ConnectHire targets three primary challenge areas that collectively undermine the effectiveness of conventional job portals and informal networking channels.",
    ], bullets=[
        "<b>Difficulty finding relevant jobs:</b> Generic keyword search returns large result sets with weak relevance ordering. Candidates expend significant effort filtering listings that do not match their experience level, location preferences, compensation expectations, or skill profiles.",
        "<b>Inefficient recruitment processes:</b> Recruiters receive applications from broadly qualified and poorly qualified candidates alike, lacking automated pre-screening mechanisms. Manual review cycles extend time-to-hire and increase operational cost per placement.",
        "<b>Lack of centralized professional networking:</b> Career platforms often prioritise job listings over relationship building. Without integrated connection management, candidates cannot easily discover warm introduction paths, mutual contacts at target companies, or community-driven opportunity signals.",
    ]))

    # 4. Objectives
    story.extend(section(styles, "4. Objectives", [
        "The ConnectHire project establishes clear functional and architectural objectives that guide system design and evaluation.",
    ], bullets=[
        "<b>Job searching:</b> Provide candidates with powerful search and filtering capabilities across active job listings, supporting keyword queries, location filters, skill requirements, work mode preferences, salary thresholds, and experience levels.",
        "<b>Professional networking:</b> Enable users to send, receive, and manage connection requests, building a persistent professional graph that supports discovery of mutual contacts and second-degree relationships.",
        "<b>Recruitment management:</b> Equip recruiters with tools to create and manage job postings, review applicant pipelines, update application statuses, and monitor hiring analytics through dedicated dashboards.",
        "<b>Recommendation systems:</b> Deliver personalised job recommendations based on skill overlap, location fit, user preferences, and listing recency, with transparent scoring that candidates can understand and trust.",
        "<b>Administrative oversight:</b> Provide platform administrators with user management, job moderation, and system health monitoring capabilities to maintain marketplace quality and operational reliability.",
    ]))

    # 5. Proposed Solution
    story.extend(section(styles, "5. Proposed Solution", [
        "ConnectHire addresses identified challenges through a three-tier web application architecture comprising a React-based presentation layer, a Node.js and Express REST API, and a MongoDB document database. The solution centralises user identity, job inventory, application records, and connection relationships within a coherent data model accessible through authenticated API endpoints.",
        "Candidates interact with the platform through role-specific dashboards that consolidate job search, personalised recommendations, application tracking, profile management, and network growth tools. Recruiters access a parallel workspace focused on job lifecycle management and applicant pipeline control. Administrators operate a moderation console with visibility into platform-wide metrics and user activity.",
        "The system's design philosophy emphasises modularity within a monolithic deployment model. Authentication, job management, applications, connections, and recommendations are implemented as distinct logical modules with clear API boundaries, enabling future extraction into independently scalable microservices without requiring fundamental redesign.",
        "Search and recommendation subsystems employ transparent, explainable scoring algorithms in the current implementation, with documented pathways toward Elasticsearch-powered full-text search and collaborative filtering at production scale.",
    ]))

    # 6. System Features
    story.extend(section(styles, "6. System Features", [
        "ConnectHire delivers role-specific feature sets tailored to the distinct workflows of candidates, recruiters, and administrators.",
    ], subsections=[
        ("6.1 Candidate Features", [], [
            "<b>Registration and login:</b> Secure account creation with role selection and JWT-based session management.",
            "<b>Profile management:</b> Comprehensive professional profiles including headline, biography, location, education history, work experience, and profile photo.",
            "<b>Skill management:</b> Declarative skill tags that power search matching and recommendation scoring.",
            "<b>Job search:</b> Keyword and filter-driven discovery across active listings with sorting by relevance and recency.",
            "<b>Job application:</b> One-click application submission with duplicate-application prevention enforced at the database level.",
            "<b>Recommendations:</b> Personalised job suggestions ranked by explainable match scores with visible skill overlap.",
            "<b>Connections:</b> Professional networking through connection requests, acceptance workflows, and network visualisation.",
            "<b>Dashboard analytics:</b> Profile views, application pipeline status, saved jobs, and career momentum indicators.",
        ]),
        ("6.2 Recruiter Features", [], [
            "<b>Job posting:</b> Creation of detailed job listings with title, description, required skills, compensation range, location, work mode, and employment type.",
            "<b>Applicant management:</b> Review of applications with status transitions including Applied, Shortlisted, Rejected, and Hired.",
            "<b>Hiring analytics:</b> Visual dashboards tracking applicant volume, shortlist rates, and interview scheduling metrics.",
            "<b>Job lifecycle control:</b> Update and close listings with ownership-based access restrictions.",
        ]),
        ("6.3 Administrator Features", [], [
            "<b>User management:</b> Platform-wide user listing, role visibility, and account moderation capabilities.",
            "<b>Job management:</b> Oversight of active listings with authority to modify or remove postings across all recruiters.",
            "<b>System health monitoring:</b> Service status indicators for API, database, search index, and ancillary services.",
            "<b>Platform analytics:</b> Aggregate metrics on user growth, recruiter activity, and job marketplace performance.",
        ]),
    ]))

    story.append(PageBreak())

    # 7. System Architecture
    story.append(Paragraph("7. System Architecture", styles["h1"]))
    story.append(Paragraph(
        "ConnectHire follows a client–server architecture with clear separation between presentation, application logic, and data persistence layers. The frontend communicates exclusively through HTTPS REST API calls, carrying JWT tokens for authenticated requests.",
        styles["body"],
    ))
    story.append(Spacer(1, 0.2 * cm))
    story.append(DiagramFlowable(build_architecture_diagram(), 460, 280))
    story.append(Spacer(1, 0.3 * cm))
    story.extend(section(styles, "", [], subsections=[
        ("7.1 Frontend Layer", [
            "The presentation tier is built with React and Vite, delivering a responsive single-page application with client-side routing. The interface supports light and dark themes, role-aware navigation, interactive dashboards with data visualisation, and optimistic user feedback through toast notifications. The frontend can operate with demonstration data when the backend is unavailable, ensuring the platform remains explorable during development and presentation.",
        ]),
        ("7.2 Backend Layer", [
            "The application server is implemented in Node.js using the Express framework. It exposes a RESTful API organised into resource-oriented endpoints for authentication, user profiles, jobs, applications, connections, and recommendations. Middleware handles cross-cutting concerns including security headers, CORS policy, request logging, JSON parsing, authentication verification, and role-based authorisation.",
        ]),
        ("7.3 Database Layer", [
            "MongoDB serves as the primary data store, leveraging its flexible document model to represent users, jobs, applications, and connections as self-contained documents with embedded arrays and references. Text indexes on job collections support keyword search, while compound unique indexes enforce business invariants such as one application per candidate per job.",
        ]),
        ("7.4 API Communication", [
            "All client–server communication follows REST conventions over HTTP. Unauthenticated endpoints support registration and login. Protected endpoints require a Bearer token in the Authorization header. Responses use JSON format with consistent error messaging. Pagination parameters on list endpoints prepare the API for large dataset handling at scale.",
        ]),
    ]))

    # 8. Technology Stack
    story.extend(section(styles, "8. Technology Stack", [
        "Technology selection prioritised developer productivity, ecosystem maturity, alignment with industry practice, and suitability for demonstrating system design concepts in an academic context.",
    ], subsections=[
        ("8.1 React", ["React was selected for the frontend due to its component-based architecture, virtual DOM performance, extensive ecosystem, and widespread adoption in production applications. It enables declarative UI construction with efficient state management across complex dashboard interfaces."]),
        ("8.2 Node.js and Express", ["Node.js provides a unified JavaScript runtime across frontend and backend, reducing context switching during development. Express offers a minimal, unopinionated HTTP framework with mature middleware support for security, logging, and routing—ideal for REST API construction."]),
        ("8.3 MongoDB", ["MongoDB's document-oriented model naturally represents heterogeneous user profiles, job listings with variable skill requirements, and relationship edges without rigid schema migrations. Its text indexing capabilities support the project's search requirements, while aggregation pipelines enable connection graph queries."]),
        ("8.4 JWT Authentication", ["JSON Web Tokens enable stateless authentication that scales horizontally across multiple API server instances without shared session storage. Tokens encode user identity and role claims with configurable expiration, supporting the platform's security model."]),
        ("8.5 Tailwind CSS", ["Tailwind CSS provides utility-first styling that accelerates responsive interface development while maintaining design consistency. Its dark mode support and component composition patterns align with modern UI expectations demonstrated in the ConnectHire interface."]),
        ("8.6 Supporting Technologies", [], [
            "Vite for fast development builds and optimised production bundling.",
            "React Router for client-side navigation across role-specific views.",
            "Recharts for interactive data visualisation in dashboards.",
            "bcryptjs for password hashing with configurable work factor.",
            "Helmet for HTTP security header management.",
            "Mongoose for schema validation and database interaction.",
        ]),
    ]))

    # 9. Database Design
    story.append(Paragraph("9. Database Design", styles["h1"]))
    story.append(Paragraph(
        "The ConnectHire data model comprises four primary collections that capture the core entities and relationships within the professional networking and recruitment domain. Foreign key references link documents while preserving the flexibility of MongoDB's document structure.",
        styles["body"],
    ))
    story.append(Spacer(1, 0.2 * cm))
    story.append(DiagramFlowable(build_er_diagram(), 460, 220))
    story.append(Spacer(1, 0.3 * cm))
    story.extend(section(styles, "", [], subsections=[
        ("9.1 Users Collection", [], [
            "Stores identity credentials, role designation, professional profile data, skill arrays, education and experience histories, company information for recruiters, job search preferences, and denormalised connection identifiers.",
            "Unique index on email ensures account uniqueness. Password field is excluded from default query projections.",
        ]),
        ("9.2 Jobs Collection", [], [
            "Contains job title, company name, description, required skills, experience requirements, salary range with currency, location, work mode, employment type, recruiter reference, status lifecycle, and posting date.",
            "Compound text index spans title, company, description, skills, and location for keyword search relevance scoring.",
        ]),
        ("9.3 Applications Collection", [], [
            "Represents the relationship between a candidate and a job posting, including application status, optional cover note, and application timestamp.",
            "Unique compound index on candidate and job identifiers prevents duplicate applications—a critical concurrency-safe invariant.",
        ]),
        ("9.4 Connections Collection", [], [
            "Models directed connection requests between users with status tracking (Pending or Accepted). Upon acceptance, both user documents are updated with bidirectional connection references.",
            "Unique compound index on sender and receiver pairs prevents duplicate connection requests.",
        ]),
    ]))

    story.append(PageBreak())

    # 10. Authentication and Security
    story.extend(section(styles, "10. Authentication and Security", [
        "Security is implemented as a defence-in-depth strategy spanning authentication, authorisation, data protection, and API hardening.",
    ], subsections=[
        ("10.1 JWT-Based Authentication", [
            "Upon successful registration or login, the server issues a signed JWT containing the user's identifier and role. Clients attach this token to subsequent requests. The protect middleware validates token signature and expiration before loading the user document into the request context.",
        ]),
        ("10.2 Password Encryption", [
            "Passwords are never stored in plaintext. The bcrypt hashing algorithm with a work factor of twelve transforms passwords into irreversible hashes before persistence. Login verification compares submitted passwords against stored hashes using constant-time comparison.",
        ]),
        ("10.3 Role-Based Access Control", [
            "Three roles—candidate, recruiter, and admin—govern endpoint accessibility. Authorisation middleware enforces role requirements at the route level: only candidates may submit applications; only recruiters and admins may create jobs; only admins may list all users. Admin self-registration through public endpoints is explicitly blocked.",
        ]),
        ("10.4 Additional Security Measures", [], [
            "Helmet middleware sets protective HTTP headers.",
            "CORS restricts cross-origin requests to the configured client origin.",
            "Request body size limits prevent payload abuse.",
            "Ownership checks ensure recruiters modify only their own job postings.",
            "Input validation on registration enforces minimum password length and required fields.",
        ]),
    ]))

    # 11. Job Search System
    story.extend(section(styles, "11. Job Search System", [
        "The job search subsystem enables candidates to discover relevant opportunities through combined keyword and structured filtering capabilities.",
    ], subsections=[
        ("11.1 Search Functionality", [
            "Users submit keyword queries that match against job titles, company names, descriptions, required skills, and locations. MongoDB text indexes score documents by relevance when keywords are present; otherwise, results sort by posting recency.",
        ]),
        ("11.2 Filtering", [
            "Structured filters narrow results by location (case-insensitive pattern matching), required skills (set intersection), work mode (Remote, Hybrid, On-site), minimum salary threshold, and maximum experience requirement. Filters compose with keyword search to produce refined result sets.",
        ]),
        ("11.3 Search Indexing", [
            "The current implementation leverages MongoDB compound text indexes for inverted-index-style retrieval. This approach suits moderate data volumes and demonstrates search indexing concepts without additional infrastructure.",
        ]),
        ("11.4 Elasticsearch Concept", [
            "At production scale, job creation and update events would propagate through a change stream to Elasticsearch or OpenSearch. Denormalised search documents would enable BM25 relevance ranking, fuzzy matching for typo tolerance, synonym expansion, autocomplete suggestions, and faceted navigation—capabilities that outperform database-native text search as corpus size grows into millions of listings.",
        ]),
    ]))

    # 12. Recommendation System
    story.append(Paragraph("12. Recommendation System", styles["h1"]))
    story.append(Paragraph(
        "ConnectHire delivers personalised job recommendations through a transparent, weighted scoring model that candidates can interpret and trust.",
        styles["body"],
    ))
    story.append(Spacer(1, 0.15 * cm))
    story.append(DiagramFlowable(build_recommendation_flow(), 460, 100))
    story.append(Spacer(1, 0.25 * cm))
    story.extend(section(styles, "", [], subsections=[
        ("12.1 Skill-Based Matching", [
            "The primary recommendation signal derives from overlap between a candidate's declared skills and each job's required skills. The skill score represents the proportion of required skills the candidate possesses, weighted at seventy-five percent of the final match percentage.",
        ]),
        ("12.2 Location and Preference Fit", [
            "Location alignment contributes up to fifteen percent when a job's location matches one of the candidate's preferred locations. This ensures geographic preferences influence ranking without excluding remote opportunities when configured.",
        ]),
        ("12.3 Recency Signal", [
            "Recently posted jobs receive a recency bonus of up to ten percent, decaying over a three-hundred-day window. This prioritises fresh opportunities while still surfacing older listings with strong skill alignment.",
        ]),
        ("12.4 Collaborative Filtering Concepts", [
            "While the current implementation uses content-based matching, production evolution would incorporate collaborative filtering: analysing application, save, and hire patterns across similar candidate cohorts to discover jobs that peers found valuable. Behavioral signals would feed offline feature pipelines, with online re-ranking models adjusting scores per request. An explanation layer would persist, ensuring candidates understand why each job was recommended.",
        ]),
    ]))

    # 13. Professional Networking
    story.extend(section(styles, "13. Professional Networking", [
        "Professional networking is a first-class capability within ConnectHire, recognising that career opportunities often flow through relationships rather than cold applications alone.",
    ], subsections=[
        ("13.1 User Connections", [
            "Users initiate connection requests directed at other platform members. Requests enter a Pending state until the recipient accepts or ignores them. Accepted connections update both participants' profiles with bidirectional references, enabling network visualisation and mutual connection discovery.",
        ]),
        ("13.2 Graph Relationships", [
            "The connection model forms a directed graph during the request phase that becomes an undirected relationship upon acceptance. User documents maintain denormalised arrays of accepted connection identifiers for efficient neighbour lookups without requiring graph traversal on every query.",
        ]),
        ("13.3 Graph Database Concepts", [
            "For the current implementation scale, MongoDB aggregation pipelines suffice for mutual connection queries and second-degree discovery. At production scale, accepted connection edges would be projected into a dedicated graph database such as Neo4j. Graph-native storage enables efficient multi-hop traversals for 'people you may know' suggestions, shortest path queries between users, and community detection algorithms that identify professional clusters and influence networks.",
        ]),
    ]))

    # 14. Search Ranking
    story.extend(section(styles, "14. Search Ranking", [
        "Search ranking determines the order in which job listings appear to candidates, directly influencing discovery quality and platform engagement.",
    ], bullets=[
        "<b>Text relevance:</b> When keywords are provided, MongoDB text search scores documents by term frequency and field weighting, surfacing listings with strongest textual alignment to the query.",
        "<b>Skills matching:</b> Filter-based skill intersection ensures returned jobs require skills the candidate is actively searching for, complementing keyword relevance with structured competency alignment.",
        "<b>Location:</b> Geographic filters and preference-aware recommendation scoring ensure location-sensitive candidates see locally relevant or remote-aligned opportunities first.",
        "<b>User preferences:</b> Stored preferences for locations, job types, and minimum salary inform recommendation ranking, personalising results beyond generic search ordering.",
        "<b>Recency:</b> Temporal signals bias ranking toward recently posted listings, reflecting the competitive nature of job markets where early applicants often receive preferential consideration.",
        "<b>Production re-ranking:</b> At scale, a dedicated re-ranking stage would combine candidate generation from search indexes with machine-learned models incorporating click-through rates, application conversion, and explicit user feedback signals.",
    ]))

    story.append(PageBreak())

    # 15. Scalability Concepts
    story.extend(section(styles, "15. Scalability Concepts", [
        "Although ConnectHire is deployed as a modular monolith suitable for academic demonstration, its architecture incorporates design patterns that support horizontal scaling and production hardening.",
    ], subsections=[
        ("15.1 Distributed Recommendation Systems", [
            "Recommendation computation would migrate to offline batch workers that precompute candidate job sets per user profile. Results would be cached in a fast key-value store, with lightweight online re-ranking adjusting scores at request time. This separation keeps API latency low regardless of corpus size.",
        ]),
        ("15.2 Batch Processing", [
            "Event-driven pipelines would process job updates, user profile changes, and behavioral signals asynchronously. Message queues decouple write operations from search index synchronisation, analytics aggregation, email notifications, and graph projection tasks.",
        ]),
        ("15.3 Load Balancing", [
            "Stateless Express API instances can scale horizontally behind a load balancer or API gateway. JWT-based authentication eliminates server-side session affinity requirements, enabling arbitrary request routing across the server pool.",
        ]),
        ("15.4 Future Scalability Pathways", [], [
            "MongoDB replica sets for high availability and read scaling.",
            "Collection sharding by user or job identifier for write throughput.",
            "Redis caching for hot job details, search results, and rate limiting.",
            "Object storage and CDN for profile photos and resume files.",
            "Cursor-based pagination replacing offset pagination for deep result sets.",
            "Metrics and observability covering latency percentiles, error rates, and recommendation quality.",
        ]),
    ]))

    # 16. Advantages
    story.extend(section(styles, "16. Advantages", [], [
        "Unified platform combining job search, recommendations, applications, and professional networking in a single user experience.",
        "Role-based architecture cleanly separates candidate, recruiter, and administrator workflows without code duplication.",
        "Explainable recommendation scoring builds candidate trust and supports system design evaluation.",
        "Modular API design enables independent evolution and future microservice extraction.",
        "Modern technology stack aligns with industry standards, demonstrating practical full-stack development competence.",
        "Responsive, accessible interface with dark mode support enhances usability across devices.",
        "Security-first design with JWT authentication, password hashing, and middleware-based authorisation.",
        "Database constraints enforce critical business rules such as duplicate application prevention.",
        "Demonstration mode ensures the platform remains presentable without live database connectivity.",
    ]))

    # 17. Limitations
    story.extend(section(styles, "17. Limitations", [], [
        "Search relies on MongoDB text indexes rather than dedicated search infrastructure, limiting fuzzy matching and faceted navigation at scale.",
        "Recommendations use content-based scoring without behavioral or collaborative filtering signals.",
        "Connection graph queries are MongoDB-based rather than graph-database optimised for multi-hop traversal.",
        "Real-time messaging between users is not implemented.",
        "Resume upload, parsing, and analysis capabilities are absent.",
        "Email verification, multi-factor authentication, and refresh token rotation are not included in the current scope.",
        "The frontend demonstration layer can operate independently of the API, which may obscure full-stack integration during casual exploration.",
        "No automated test suite or continuous integration pipeline is included.",
    ]))

    # 18. Future Enhancements
    story.extend(section(styles, "18. Future Enhancements", [
        "ConnectHire's modular architecture provides a clear roadmap for feature expansion and production hardening.",
    ], bullets=[
        "<b>AI-powered recommendations:</b> Integration of embedding models and large-language-model-assisted job matching for semantic skill alignment beyond keyword overlap.",
        "<b>Messaging system:</b> Real-time direct messaging and recruiter–candidate conversation threads with notification delivery.",
        "<b>Resume analysis:</b> Automated resume parsing, skill extraction, and gap analysis against job requirements.",
        "<b>Notifications:</b> Push, email, and in-app notification systems for application updates, connection requests, and job alerts.",
        "<b>Company pages:</b> Dedicated employer profiles with branding, employee listings, and aggregated job inventories.",
        "<b>Elasticsearch integration:</b> Full-text search with autocomplete, synonyms, and BM25 ranking.",
        "<b>Graph database projection:</b> Neo4j integration for advanced network analytics and introduction path discovery.",
        "<b>Mobile applications:</b> Native or cross-platform mobile clients for on-the-go job discovery and networking.",
    ]))

    # 19. Conclusion
    story.extend(section(styles, "19. Conclusion", [
        "ConnectHire demonstrates how contemporary web technologies can be orchestrated to address real-world challenges in professional networking and recruitment. By integrating job search, explainable recommendations, application management, and connection graph capabilities within a secure, role-aware platform, the project illustrates fundamental system design principles applicable to industry-scale career platforms.",
        "The architectural decisions—modular monolith deployment, document-oriented data modelling, stateless JWT authentication, transparent scoring algorithms, and documented scalability pathways—reflect deliberate trade-offs between implementation complexity and demonstrable functionality appropriate for academic evaluation.",
        "ConnectHire's relevance extends beyond its immediate feature set. It serves as a pedagogical vehicle for exploring search indexing, recommendation system design, graph relationship modelling, distributed systems concepts, and security engineering—competencies essential for modern software architects and engineers building the next generation of professional networking platforms.",
        "As the labour market continues to digitise and professional relationships increasingly mediate career outcomes, systems like ConnectHire represent the architectural patterns and design thinking required to build platforms that are simultaneously scalable, trustworthy, and genuinely useful to the professionals they serve.",
    ]))

    doc = BaseDocTemplate(
        OUTPUT,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=1.8 * cm,
    )
    frame = Frame(MARGIN, 1.8 * cm, PAGE_W - 2 * MARGIN, PAGE_H - MARGIN - 1.8 * cm, id="normal")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame])])
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated: {OUTPUT}")


if __name__ == "__main__":
    main()
