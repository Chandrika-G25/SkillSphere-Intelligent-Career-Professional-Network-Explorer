import logging
from database.connection import db_manager
from database.mock_graph import mock_graph

logger = logging.getLogger("SkillSphere.Repository")

class GraphRepository:
    """
    Graph Repository providing parameterized Cypher query execution for CognoDB Cloud
    and transparent fallback routing to mock_graph when running locally.
    """

    @staticmethod
    def get_counts():
        if db_manager.is_mock_mode():
            return mock_graph.get_dashboard_metrics()["counts"]

        cypher = """
        MATCH (p:Person) WITH count(p) as people_count
        MATCH (s:Skill) WITH people_count, count(s) as skill_count
        MATCH (c:Company) WITH people_count, skill_count, count(c) as company_count
        MATCH (j:Job) WITH people_count, skill_count, company_count, count(j) as job_count
        MATCH (cert:Certification) WITH people_count, skill_count, company_count, job_count, count(cert) as cert_count
        MATCH ()-[r]->() WITH people_count, skill_count, company_count, job_count, cert_count, count(r) as rel_count
        RETURN people_count, skill_count, company_count, job_count, cert_count, rel_count
        """
        try:
            res = db_manager.execute_query(cypher)
            if res:
                row = res[0]
                return {
                    "people": row.get("people_count", 0),
                    "skills": row.get("skill_count", 0),
                    "companies": row.get("company_count", 0),
                    "jobs": row.get("job_count", 0),
                    "certifications": row.get("cert_count", 0),
                    "relationships": row.get("rel_count", 0)
                }
        except Exception as e:
            logger.error(f"Error fetching counts from CognoDB: {e}")
        return mock_graph.get_dashboard_metrics()["counts"]

    @staticmethod
    def get_all_people(query=None, designation=None, city=None, limit=100):
        if db_manager.is_mock_mode():
            return mock_graph.get_all_people(query, designation, city, limit)

        cypher = """
        MATCH (p:Person)
        WHERE ($query IS NULL OR toLower(p.name) CONTAINS toLower($query) OR toLower(p.designation) CONTAINS toLower($query) OR toLower(p.city) CONTAINS toLower($query))
          AND ($designation IS NULL OR toLower(p.designation) = toLower($designation))
          AND ($city IS NULL OR toLower(p.city) = toLower($city))
        RETURN p
        ORDER BY p.name ASC
        LIMIT $limit
        """
        params = {
            "query": query if query else None,
            "designation": designation if designation else None,
            "city": city if city else None,
            "limit": limit
        }
        res = db_manager.execute_query(cypher, params)
        return [r["p"] for r in res] if res else []

    @staticmethod
    def get_person_details(person_id):
        if db_manager.is_mock_mode():
            return mock_graph.get_person_details(person_id)

        cypher = """
        MATCH (p:Person {id: $person_id})
        OPTIONAL MATCH (p)-[:WORKS_AT]->(comp:Company)
        OPTIONAL MATCH (p)-[:HAS_SKILL]->(sk:Skill)
        OPTIONAL MATCH (p)-[:EARNED]->(cert:Certification)
        OPTIONAL MATCH (p)-[:KNOWS]-(conn:Person)
        RETURN p, comp, collect(distinct sk) as skills, collect(distinct cert) as certs, collect(distinct conn) as connections
        """
        res = db_manager.execute_query(cypher, {"person_id": str(person_id)})
        if not res:
            return None
        row = res[0]
        return {
            "person": row.get("p"),
            "company": row.get("comp"),
            "skills": [s for s in row.get("skills", []) if s],
            "certifications": [c for c in row.get("certs", []) if c],
            "connections": [c for c in row.get("connections", []) if c]
        }

    @staticmethod
    def recommend_jobs(person_id, limit=10):
        if db_manager.is_mock_mode():
            return mock_graph.recommend_jobs(person_id, limit)

        # Parameterized Cypher for multi-hop job recommendations
        cypher = """
        MATCH (p:Person {id: $person_id})-[:HAS_SKILL]->(s:Skill)
        MATCH (j:Job)-[:REQUIRES]->(s)
        OPTIONAL MATCH (c:Company)-[:POSTED]->(j)
        WITH j, c, count(distinct s) as matching_count
        MATCH (j)-[:REQUIRES]->(req:Skill)
        WITH j, c, matching_count, collect(distinct req) as required_skills, count(distinct req) as total_required
        WHERE matching_count > 0
        RETURN j as job, c as company, matching_count, total_required,
               round((toFloat(matching_count) / total_required) * 100, 1) as match_percentage,
               required_skills
        ORDER BY match_percentage DESC, matching_count DESC
        LIMIT $limit
        """
        res = db_manager.execute_query(cypher, {"person_id": str(person_id), "limit": limit})
        matches = []
        for r in res:
            job = r.get("job")
            matches.append({
                "job": job,
                "company": r.get("company"),
                "match_percentage": r.get("match_percentage", 0),
                "matching_skills_count": r.get("matching_count", 0),
                "total_required_skills": r.get("total_required", 0),
                "required_skills": r.get("required_skills", [])
            })
        return matches

    @staticmethod
    def analyze_skill_gap(person_id, job_id):
        if db_manager.is_mock_mode():
            return mock_graph.analyze_skill_gap(person_id, job_id)

        cypher = """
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
        RETURN p as person, j as job, c as company, matching_skills, missing_skills,
               collect(distinct {certification: cert, teaches_skill: m_skill}) as recommended_certs
        """
        res = db_manager.execute_query(cypher, {"person_id": str(person_id), "job_id": str(job_id)})
        if not res:
            return None
        row = res[0]
        req_count = len(row.get("matching_skills", [])) + len(row.get("missing_skills", []))
        match_pct = round((len(row.get("matching_skills", [])) / req_count) * 100, 1) if req_count > 0 else 100.0
        
        certs = [c for c in row.get("recommended_certs", []) if c and c.get("certification")]

        return {
            "person": row.get("person"),
            "job": row.get("job"),
            "company": row.get("company"),
            "match_percentage": match_pct,
            "matching_skills": row.get("matching_skills", []),
            "missing_skills": row.get("missing_skills", []),
            "recommended_certifications": certs
        }

    @staticmethod
    def friend_recommendations(person_id, limit=10):
        if db_manager.is_mock_mode():
            return mock_graph.friend_recommendations(person_id, limit)

        cypher = """
        MATCH (p:Person {id: $person_id})-[:KNOWS]-(f:Person)-[:KNOWS]-(fof:Person)
        WHERE fof.id <> $person_id AND NOT (p)-[:KNOWS]-(fof)
        WITH fof, count(distinct f) as mutual_count, collect(distinct f) as mutual_friends
        OPTIONAL MATCH (p)-[:HAS_SKILL]->(s:Skill)<-[:HAS_SKILL]-(fof)
        WITH fof, mutual_count, mutual_friends, count(distinct s) as shared_skills_count, collect(distinct s) as shared_skills
        RETURN fof as person, mutual_count, mutual_friends, shared_skills_count, shared_skills
        ORDER BY mutual_count DESC, shared_skills_count DESC
        LIMIT $limit
        """
        res = db_manager.execute_query(cypher, {"person_id": str(person_id), "limit": limit})
        recs = []
        for r in res:
            recs.append({
                "person": r.get("person"),
                "mutual_count": r.get("mutual_count", 0),
                "mutual_friends": r.get("mutual_friends", []),
                "shared_skills_count": r.get("shared_skills_count", 0),
                "shared_skills": r.get("shared_skills", [])
            })
        return recs

    @staticmethod
    def shortest_path_skills(start_skill_id, target_skill_id):
        if db_manager.is_mock_mode():
            return mock_graph.shortest_path_skills(start_skill_id, target_skill_id)

        cypher = """
        MATCH (s1:Skill {id: $start_skill_id}), (s2:Skill {id: $target_skill_id})
        MATCH p = shortestPath((s1)-[:RELATED_TO*..6]-(s2))
        RETURN [n IN nodes(p) | n] as path_nodes
        """
        res = db_manager.execute_query(cypher, {
            "start_skill_id": str(start_skill_id),
            "target_skill_id": str(target_skill_id)
        })
        if res and "path_nodes" in res[0]:
            return res[0]["path_nodes"]
        return None

    @staticmethod
    def get_visualizer_graph(filter_type="all", limit_nodes=80):
        if db_manager.is_mock_mode():
            return mock_graph.get_visualizer_graph(filter_type, limit_nodes)

        # Query CognoDB Cloud for live visualization payload
        cypher = """
        MATCH (n)
        WHERE $filter_type = 'all' OR labels(n)[0] = $filter_type
        WITH n LIMIT $limit
        MATCH (n)-[r]-(m)
        RETURN n, labels(n)[0] as n_label, r, type(r) as r_type, m, labels(m)[0] as m_label
        """
        params = {"filter_type": filter_type, "limit": limit_nodes}
        res = db_manager.execute_query(cypher, params)
        # Parse records into vis.js nodes and edges structure
        nodes = {}
        edges = []
        colors = {
            "Person": "#3b82f6", "Skill": "#10b981", "Company": "#8b5cf6",
            "Job": "#f59e0b", "Certification": "#ec4899"
        }
        for r in res:
            n = r.get("n", {})
            m = r.get("m", {})
            n_lbl = r.get("n_label", "Entity")
            m_lbl = r.get("m_label", "Entity")

            nid = f"{n_lbl}_{n.get('id')}"
            mid = f"{m_lbl}_{m.get('id')}"

            if nid not in nodes:
                n_text = n.get("name") or n.get("title") or "Node"
                n_sub = n.get("designation") or n.get("category") or n.get("industry") or n_lbl
                nodes[nid] = {
                    "id": nid, "label": n_text, "group": n_lbl,
                    "title": f"<b>{n_lbl}: {n_text}</b><br>{n_sub}",
                    "color": {"background": colors.get(n_lbl, "#64748b"), "border": "#ffffff"},
                    "shape": "dot", "size": 20
                }
            if mid not in nodes:
                m_text = m.get("name") or m.get("title") or "Node"
                m_sub = m.get("designation") or m.get("category") or m.get("industry") or m_lbl
                nodes[mid] = {
                    "id": mid, "label": m_text, "group": m_lbl,
                    "title": f"<b>{m_lbl}: {m_text}</b><br>{m_sub}",
                    "color": {"background": colors.get(m_lbl, "#64748b"), "border": "#ffffff"},
                    "shape": "dot", "size": 20
                }
            edges.append({
                "from": nid, "to": mid, "label": r.get("r_type"),
                "color": {"color": "rgba(255, 255, 255, 0.2)"}, "arrows": "to"
            })

        return {"nodes": list(nodes.values()), "edges": edges}
