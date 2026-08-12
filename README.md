# SkillSphere – Intelligent Career & Professional Network Explorer

> **Wexa AI CognoDB Take-Home Assignment Submission**  
> A graph-powered SaaS platform built with **Python 3.12+**, **Flask**, **Official Neo4j Python Driver**, **CognoDB Cloud**, **Vis.js**, and **Bootstrap 5**.

---

## 🌟 Project Overview

**SkillSphere** is an intelligent professional network platform designed to unlock hidden career opportunities, multi-hop job matches, skill gap pathways, and 2nd-degree network connections. Traditional relational databases (RDBMS) struggle with highly connected social and career graph data due to expensive multi-table `JOIN` operations. SkillSphere demonstrates why **CognoDB Cloud** (powered by Neo4j protocol & index-free adjacency) is the optimal architecture for real-world professional networks.

---

## ❓ Problem Statement & Why Graph Database?

In modern talent acquisition and social networking:
1. **Multi-hop Traversal Overhead**: Recommending jobs based on candidates' skills requires traversing candidate $\rightarrow$ skill $\rightarrow$ job $\rightarrow$ posting company $\rightarrow$ required skills. In SQL, this requires 5+ table `JOIN`s and subqueries.
2. **Recursive Path Discovery**: Finding career transition pathways between two skills (e.g. `Python` $\rightarrow$ `FastAPI` $\rightarrow$ `Microservices` $\rightarrow$ `Cloud Architecture`) requires complex recursive CTEs in SQL. In Cypher, it is a single built-in `shortestPath()` call.
3. **Friend-of-Friend Recommendations**: Identifying 2nd-degree connections while excluding direct friends requires expensive self-joins and subquery exclusions.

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

## 🔍 Cypher Queries Implemented

All Cypher queries in SkillSphere are **100% parameterized** to prevent injection and maximize CognoDB execution plan caching.

### 1. Multi-hop Job Recommendations
```cypher
MATCH (p:Person {id: $person_id})-[:HAS_SKILL]->(s:Skill)
MATCH (j:Job)-[:REQUIRES]->(s)
OPTIONAL MATCH (c:Company)-[:POSTED]->(j)
WITH j, c, count(distinct s) as matching_count
MATCH (j)-[:REQUIRES]->(req:Skill)
WITH j, c, matching_count, collect(distinct req) as required_skills, count(distinct req) as total_required
WHERE matching_count > 0
RETURN j, c, matching_count, total_required,
       round((toFloat(matching_count) / total_required) * 100, 1) as match_percentage,
       required_skills
ORDER BY match_percentage DESC, matching_count DESC
LIMIT $limit
```

### 2. Friend-of-Friend Recommendations
```cypher
MATCH (p:Person {id: $person_id})-[:KNOWS]-(f:Person)-[:KNOWS]-(fof:Person)
WHERE fof.id <> $person_id AND NOT (p)-[:KNOWS]-(fof)
WITH fof, count(distinct f) as mutual_count, collect(distinct f) as mutual_friends
OPTIONAL MATCH (p)-[:HAS_SKILL]->(s:Skill)<-[:HAS_SKILL]-(fof)
WITH fof, mutual_count, mutual_friends, count(distinct s) as shared_skills_count, collect(distinct s) as shared_skills
RETURN fof, mutual_count, mutual_friends, shared_skills_count, shared_skills
ORDER BY mutual_count DESC, shared_skills_count DESC
LIMIT $limit
```

### 3. Skill Gap & Certification Analysis
```cypher
MATCH (p:Person {id: $person_id})
MATCH (j:Job {id: $job_id})
OPTIONAL MATCH (c:Company)-[:POSTED]->(j)
MATCH (j)-[:REQUIRES]->(req:Skill)
WITH p, j, c, collect(distinct req) as req_skills
OPTIONAL MATCH (p)-[:HAS_SKILL]->(user_sk:Skill)
WITH p, j, c, req_skills, collect(distinct user_sk) as user_skills
WITH p, j, c, req_skills, user_skills,
     [s IN user_skills WHERE s IN req_skills] as matching_skills,
     [s IN req_skills WHERE NOT s IN user_skills] as missing_skills
UNWIND (CASE WHEN size(missing_skills) > 0 THEN missing_skills ELSE [null] END) as m_skill
OPTIONAL MATCH (cert:Certification)-[:TEACHES]->(m_skill)
RETURN p, j, c, matching_skills, missing_skills,
       collect(distinct {certification: cert, teaches_skill: m_skill}) as recommended_certs
```

### 4. Shortest Career Path Traversal
```cypher
MATCH (s1:Skill {id: $start_skill_id}), (s2:Skill {id: $target_skill_id})
MATCH p = shortestPath((s1)-[:RELATED_TO*..6]-(s2))
RETURN [n IN nodes(p) | n] as path_nodes
```

### 5. Related Skills Discovery
```cypher
MATCH (s:Skill {id: $skill_id})-[:RELATED_TO*1..2]-(related:Skill)
WHERE related.id <> $skill_id
RETURN distinct related, count(*) as weight
ORDER BY weight DESC LIMIT $limit
```

---

## 🚀 Setup & Execution Instructions

### 🌐 1. Provision CognoDB Cloud Instance
1. Go to [https://console.cognodb.com/signup](https://console.cognodb.com/signup) and create a free account (no credit card required).
2. Create a free **c0** instance in your preferred region (provisions in under a minute).
3. Copy your connection URI (`bolt+s://<instance-id>.databases.cognodb.cloud`) and generated password for the username `cognodb`.

### 💻 2. Local Setup
```bash
# 1. Clone repository
git clone https://github.com/your-username/skillsphere-cognodb.git
cd skillsphere-cognodb

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables (.env)
cp .env.example .env
```

Edit `.env` with your CognoDB Cloud details:
```env
COGNODB_URI=bolt+s://your-instance-id.databases.cognodb.cloud
COGNODB_USER=cognodb
COGNODB_PASSWORD=your-generated-password
SECRET_KEY=skillsphere-super-secret-key
PORT=5000
```
> *Note: If `COGNODB_URI` is left blank, SkillSphere automatically falls back to its high-fidelity local Mock Graph Engine so all features work out-of-the-box!*

### ⚡ 3. Seed Database & Run
```bash
# Seed 100 Professionals, 30 Skills, 20 Companies, 50 Jobs, 20 Certifications & 1600+ Edges
python seed.py

# Start application server
python app.py
```
Open your browser at `http://localhost:5000`.

---

## ☁️ Deployment on Render

This project includes pre-configured deployment manifests:
- [render.yaml](file:///c:/Users/chand/Desktop/congo/render.yaml) (Infrastructure-as-Code)
- [Procfile](file:///c:/Users/chand/Desktop/congo/Procfile) (`gunicorn app:app`)

### Steps to Deploy:
1. Push your repository to GitHub.
2. Log into [Render.com](https://render.com) and click **New > Blueprint**.
3. Connect your GitHub repository. Render will automatically detect `render.yaml`.
4. Set environment variables `COGNODB_URI`, `COGNODB_USER`, and `COGNODB_PASSWORD` in the Render Dashboard.
5. Click **Apply**. Render will run `pip install -r requirements.txt && python seed.py` and start `gunicorn app:app`.

---

## 📹 Mandatory Deliverables & Submission Checklist

- [x] **Graph Data Model**: 5 Node labels, 8 Typed Relationship types.
- [x] **Seed Script**: [seed.py](file:///c:/Users/chand/Desktop/congo/seed.py) with 100 Professionals & 1,600+ relationships.
- [x] **Multi-hop Cypher Queries**: Parameterized 2+ hop traversals and shortest path algorithms.
- [x] **Graceful Error Handling**: Fallback to local graph engine if database is offline.
- [ ] **Hosted Demo Link**: `https://<your-app>.onrender.com`
- [ ] **Screen Recording**: *(Include link to Loom / YouTube / Drive walkthrough)*

### Email Submission:
Send repository link and hosted app URL to **hr@wexa.ai**:
- **Subject**: `CognoDB Assignment 2 – <Your Name>`

---

## 📄 License

MIT License. Developed for the Wexa AI CognoDB Take-Home Assignment.

