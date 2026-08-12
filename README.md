# SkillSphere – Intelligent Career & Professional Network Explorer
Kindly go through the live project and experience it 
       https://skillsphere-intelligent-career.onrender.com

## 🌟 Project Overview

**SkillSphere** is an intelligent professional network platform designed to unlock hidden career opportunities, multi-hop job matches, skill gap pathways, and 2nd-degree network connections. Traditional relational databases (RDBMS) struggle with highly connected social and career graph data due to expensive multi-table `JOIN` operations. SkillSphere demonstrates why **CognoDB Cloud** (powered by Neo4j protocol & index-free adjacency) is the optimal architecture for real-world professional networks.

---

### RDBMS SQL vs CognoDB Cypher Complexity

| Feature | Relational Database (PostgreSQL / MySQL) | CognoDB Graph Database (Cypher) |
| :--- | :--- | :--- |
| **Data Representation** | Foreign keys, junction tables (`person_skills`, `job_skills`) | First-class Nodes (`Person`, `Skill`) & Directed Edges (`HAS_SKILL`, `REQUIRES`) |
| **Traversal Performance** | $O(N \log N)$ per JOIN operation | $O(1)$ Index-Free Adjacency (pointer chasing) |
| **Query Readability** | 25+ lines of SQL with nested subqueries | 4-6 lines of declarative Cypher pattern matching |
| **Schema Evolution** | Migration scripts (`ALTER TABLE`) | Flexible label & property graph schema |

---

## 📐 Graph Data Model

```mermaid
graph LR
    Person["(:Person)"] -- ":KNOWS" --> Person
    Person -- ":HAS_SKILL" --> Skill["(:Skill)"]
    Person -- ":WORKS_AT" --> Company["(:Company)"]
    Person -- ":EARNED" --> Cert["(:Certification)"]
    Company -- ":POSTED" --> Job["(:Job)"]
    Job -- ":REQUIRES" --> Skill
    Cert -- ":TEACHES" --> Skill
    Skill -- ":RELATED_TO" --> Skill
```

### Node Types
- **`Person`**: `id`, `name`, `email`, `experience`, `city`, `designation`
- **`Skill`**: `id`, `name`, `category`, `demand_score`
- **`Job`**: `id`, `title`, `salary`, `location`, `experience_required`
- **`Company`**: `id`, `name`, `industry`, `headquarters`
- **`Certification`**: `id`, `title`, `provider`

### Relationship Edges
- `(Person)-[:KNOWS]->(Person)`
- `(Person)-[:HAS_SKILL]->(Skill)`
- `(Person)-[:WORKS_AT]->(Company)`
- `(Job)-[:REQUIRES]->(Skill)`
- `(Company)-[:POSTED]->(Job)`
- `(Person)-[:EARNED]->(Certification)`
- `(Certification)-[:TEACHES]->(Skill)`
- `(Skill)-[:RELATED_TO]->(Skill)`

---

## 🏗️ System Architecture

```mermaid
graph TD
    Client["Browser Frontend (Bootstrap 5, Vis.js, Chart.js)"] <--> Flask["Flask Web Server (App Factory & Blueprints)"]
    Flask <--> Services["Service Layer (GraphService, RecommendationService)"]
    Services <--> Repository["Graph Repository (Parameterized Cypher)"]
    Repository <--> DBManager["Database Connection Manager"]
    DBManager <-->|Bolt Protocol / neo4j+s| CognoDB["CognoDB Cloud (Neo4j Protocol)"]
    DBManager <-->|Fallback Mode| MockGraph["In-Memory Mock Graph Engine"]
```

---

## ✨ Core Features

1. **Interactive Network Dashboard**: Live count KPIs (100 Professionals, 30 Skills, 20 Companies, 50 Jobs, 20 Certifications, 1600+ Edges), skill demand charts, and degree centrality influencers.
2. **Professional Directory**: Search and filter 100 professionals by name, city, designation, or company.
3. **Multi-hop Job Recommendation Engine**: Matches candidates to jobs via `(Person)-[:HAS_SKILL]->(Skill)<-[:REQUIRES]-(Job)`. Computes match scores and missing skill gaps.
4. **Skill Gap & Certification Pathway Analyzer**: Compares candidate skills against job criteria and recommends certifications via `(Certification)-[:TEACHES]->(Missing Skill)`.
5. **Friend-of-Friend Recommendation Engine**: Discovers 2nd-degree network opportunities via `(Person)-[:KNOWS]->(Person)-[:KNOWS]->(Person)`, ranking by mutual friend counts.
6. **Career Path Explorer**: Calculates shortest skill bridge transitions between arbitrary skills using Cypher `shortestPath()`.
7. **Interactive Vis.js Network Canvas**: Physics-simulated graph canvas with node filters, fit controls, and inspector drawer.
8. **SQL vs Cypher Technical Comparison**: Interactive side-by-side benchmark page contrasting RDBMS SQL vs Cypher.

---

