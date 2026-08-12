import json
import math
from collections import deque

class MockGraphEngine:
    """
    In-Memory Graph Engine that simulates Neo4j / CognoDB Bolt Cypher operations
    when live CognoDB Cloud credentials are not provided or during offline demonstration mode.
    """
    def __init__(self):
        self.nodes = {
            "Person": {},
            "Skill": {},
            "Company": {},
            "Job": {},
            "Certification": {}
        }
        # list of dicts: {"start_node": (label, id), "type": rel_type, "end_node": (label, id), "properties": {}}
        self.relationships = []

    def clear(self):
        for k in self.nodes:
            self.nodes[k] = {}
        self.relationships = []

    def add_node(self, label, node_id, properties):
        props = dict(properties)
        props['id'] = node_id
        self.nodes[label][str(node_id)] = props

    def add_relationship(self, start_label, start_id, rel_type, end_label, end_id, properties=None):
        self.relationships.append({
            "start_label": start_label,
            "start_id": str(start_id),
            "type": rel_type,
            "end_label": end_label,
            "end_id": str(end_id),
            "properties": properties or {}
        })

    def count_nodes(self, label=None):
        if label:
            return len(self.nodes.get(label, {}))
        return sum(len(n) for n in self.nodes.values())

    def count_relationships(self, rel_type=None):
        if rel_type:
            return sum(1 for r in self.relationships if r["type"] == rel_type)
        return len(self.relationships)

    def get_person(self, person_id):
        return self.nodes["Person"].get(str(person_id))

    def get_job(self, job_id):
        return self.nodes["Job"].get(str(job_id))

    def get_all_people(self, query=None, designation=None, city=None, limit=100):
        res = list(self.nodes["Person"].values())
        if query:
            q = query.lower()
            res = [p for p in res if q in p["name"].lower() or q in p["designation"].lower() or q in p["city"].lower()]
        if designation:
            res = [p for p in res if p["designation"].lower() == designation.lower()]
        if city:
            res = [p for p in res if p["city"].lower() == city.lower()]
        return res[:limit]

    def get_person_details(self, person_id):
        pid = str(person_id)
        person = self.nodes["Person"].get(pid)
        if not person:
            return None

        # Company
        company = None
        for r in self.relationships:
            if r["start_label"] == "Person" and r["start_id"] == pid and r["type"] == "WORKS_AT":
                company = self.nodes["Company"].get(r["end_id"])
                break

        # Skills
        skills = []
        for r in self.relationships:
            if r["start_label"] == "Person" and r["start_id"] == pid and r["type"] == "HAS_SKILL":
                sk = self.nodes["Skill"].get(r["end_id"])
                if sk:
                    skills.append(sk)

        # Certifications
        certs = []
        for r in self.relationships:
            if r["start_label"] == "Person" and r["start_id"] == pid and r["type"] == "EARNED":
                c = self.nodes["Certification"].get(r["end_id"])
                if c:
                    certs.append(c)

        # Connections (KNOWS)
        connections = []
        for r in self.relationships:
            if r["type"] == "KNOWS":
                if r["start_label"] == "Person" and r["start_id"] == pid:
                    target = self.nodes["Person"].get(r["end_id"])
                    if target: connections.append(target)
                elif r["end_label"] == "Person" and r["end_id"] == pid:
                    target = self.nodes["Person"].get(r["start_id"])
                    if target: connections.append(target)

        # Remove duplicate connections
        seen_conn = set()
        unique_connections = []
        for c in connections:
            if c["id"] not in seen_conn:
                seen_conn.add(c["id"])
                unique_connections.append(c)

        return {
            "person": person,
            "company": company,
            "skills": skills,
            "certifications": certs,
            "connections": unique_connections
        }

    def recommend_jobs(self, person_id, limit=10):
        pid = str(person_id)
        person = self.nodes["Person"].get(pid)
        if not person:
            return []

        # Person's skill IDs
        user_skills = set(
            r["end_id"] for r in self.relationships 
            if r["start_label"] == "Person" and r["start_id"] == pid and r["type"] == "HAS_SKILL"
        )

        job_matches = []
        for jid, job in self.nodes["Job"].items():
            # Required skills for this job
            req_skills = [
                self.nodes["Skill"].get(r["end_id"])
                for r in self.relationships
                if r["start_label"] == "Job" and r["start_id"] == jid and r["type"] == "REQUIRES"
            ]
            req_skills = [s for s in req_skills if s]
            req_skill_ids = set(s["id"] for s in req_skills)

            if not req_skill_ids:
                continue

            matching_skill_ids = user_skills.intersection(req_skill_ids)
            missing_skill_ids = req_skill_ids - user_skills

            match_pct = round((len(matching_skill_ids) / len(req_skill_ids)) * 100, 1)

            # Get posting company
            company = None
            for r in self.relationships:
                if r["start_label"] == "Company" and r["type"] == "POSTED" and r["end_id"] == jid:
                    company = self.nodes["Company"].get(r["start_id"])
                    break

            if match_pct > 0:
                job_matches.append({
                    "job": job,
                    "company": company,
                    "match_percentage": match_pct,
                    "matching_skills_count": len(matching_skill_ids),
                    "total_required_skills": len(req_skill_ids),
                    "matching_skills": [self.nodes["Skill"][sid] for sid in matching_skill_ids if sid in self.nodes["Skill"]],
                    "missing_skills": [self.nodes["Skill"][sid] for sid in missing_skill_ids if sid in self.nodes["Skill"]]
                })

        job_matches.sort(key=lambda x: (x["match_percentage"], x["matching_skills_count"]), reverse=True)
        return job_matches[:limit]

    def analyze_skill_gap(self, person_id, job_id):
        pid = str(person_id)
        jid = str(job_id)
        person = self.nodes["Person"].get(pid)
        job = self.nodes["Job"].get(jid)

        if not person or not job:
            return None

        # Existing person skills
        user_skills = set(
            r["end_id"] for r in self.relationships 
            if r["start_label"] == "Person" and r["start_id"] == pid and r["type"] == "HAS_SKILL"
        )

        # Required skills for job
        req_skills = set(
            r["end_id"] for r in self.relationships 
            if r["start_label"] == "Job" and r["start_id"] == jid and r["type"] == "REQUIRES"
        )

        matching_ids = user_skills.intersection(req_skills)
        missing_ids = req_skills - user_skills

        matching_skills = [self.nodes["Skill"][sid] for sid in matching_ids if sid in self.nodes["Skill"]]
        missing_skills = [self.nodes["Skill"][sid] for sid in missing_ids if sid in self.nodes["Skill"]]

        # Find Certifications that TEACH missing skills
        recommended_certs = []
        for missing_sid in missing_ids:
            for r in self.relationships:
                if r["start_label"] == "Certification" and r["type"] == "TEACHES" and r["end_id"] == missing_sid:
                    cert = self.nodes["Certification"].get(r["start_id"])
                    if cert and cert not in recommended_certs:
                        target_sk = self.nodes["Skill"].get(missing_sid)
                        recommended_certs.append({
                            "certification": cert,
                            "teaches_skill": target_sk
                        })

        company = None
        for r in self.relationships:
            if r["start_label"] == "Company" and r["type"] == "POSTED" and r["end_id"] == jid:
                company = self.nodes["Company"].get(r["start_id"])
                break

        match_pct = round((len(matching_ids) / len(req_skills)) * 100, 1) if req_skills else 100.0

        return {
            "person": person,
            "job": job,
            "company": company,
            "match_percentage": match_pct,
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "recommended_certifications": recommended_certs
        }

    def friend_recommendations(self, person_id, limit=10):
        pid = str(person_id)
        if pid not in self.nodes["Person"]:
            return []

        # Direct 1st-degree friends
        direct_friends = set()
        for r in self.relationships:
            if r["type"] == "KNOWS":
                if r["start_label"] == "Person" and r["start_id"] == pid:
                    direct_friends.add(r["end_id"])
                elif r["end_label"] == "Person" and r["end_id"] == pid:
                    direct_friends.add(r["start_id"])

        # Find 2nd degree friends (friend of friend)
        fof_counts = {} # candidate_id -> list of mutual_friend_ids
        for f_id in direct_friends:
            for r in self.relationships:
                if r["type"] == "KNOWS":
                    cand = None
                    if r["start_label"] == "Person" and r["start_id"] == f_id:
                        cand = r["end_id"]
                    elif r["end_label"] == "Person" and r["end_id"] == f_id:
                        cand = r["start_id"]

                    if cand and cand != pid and cand not in direct_friends:
                        if cand not in fof_counts:
                            fof_counts[cand] = set()
                        fof_counts[cand].add(f_id)

        recommendations = []
        for cand_id, mutuals in fof_counts.items():
            candidate = self.nodes["Person"].get(cand_id)
            if not candidate:
                continue

            mutual_people = [self.nodes["Person"][mid] for mid in mutuals if mid in self.nodes["Person"]]
            
            # Shared skills count
            cand_skills = set(
                r["end_id"] for r in self.relationships 
                if r["start_label"] == "Person" and r["start_id"] == cand_id and r["type"] == "HAS_SKILL"
            )
            my_skills = set(
                r["end_id"] for r in self.relationships 
                if r["start_label"] == "Person" and r["start_id"] == pid and r["type"] == "HAS_SKILL"
            )
            shared_skills = cand_skills.intersection(my_skills)

            recommendations.append({
                "person": candidate,
                "mutual_count": len(mutuals),
                "mutual_friends": mutual_people,
                "shared_skills_count": len(shared_skills),
                "shared_skills": [self.nodes["Skill"][sid] for sid in shared_skills if sid in self.nodes["Skill"]]
            })

        recommendations.sort(key=lambda x: (x["mutual_count"], x["shared_skills_count"]), reverse=True)
        return recommendations[:limit]

    def shortest_path_skills(self, start_skill_id, target_skill_id):
        s1 = str(start_skill_id)
        s2 = str(target_skill_id)

        if s1 not in self.nodes["Skill"] or s2 not in self.nodes["Skill"]:
            return None

        if s1 == s2:
            return [self.nodes["Skill"][s1]]

        # Adjacency list for RELATED_TO
        adj = {}
        for sk_id in self.nodes["Skill"]:
            adj[sk_id] = set()

        for r in self.relationships:
            if r["type"] == "RELATED_TO" and r["start_label"] == "Skill" and r["end_label"] == "Skill":
                adj[r["start_id"]].add(r["end_id"])
                adj[r["end_id"]].add(r["start_id"])

        # BFS
        queue = deque([[s1]])
        visited = {s1}

        while queue:
            path = queue.popleft()
            curr = path[-1]

            if curr == s2:
                return [self.nodes["Skill"][node_id] for node_id in path if node_id in self.nodes["Skill"]]

            for neighbor in adj.get(curr, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    new_path = list(path)
                    new_path.append(neighbor)
                    queue.append(new_path)

        return None

    def get_visualizer_graph(self, filter_type="all", limit_nodes=80):
        """
        Formats node & edge data payload for Vis.js dynamic rendering
        """
        nodes = []
        edges = []

        colors = {
            "Person": "#3b82f6",      # Blue
            "Skill": "#10b981",       # Emerald Green
            "Company": "#8b5cf6",     # Purple
            "Job": "#f59e0b",         # Amber
            "Certification": "#ec4899" # Pink
        }

        shape_icons = {
            "Person": "person",
            "Skill": "code",
            "Company": "building",
            "Job": "briefcase",
            "Certification": "award"
        }

        added_node_ids = set()

        for label, node_map in self.nodes.items():
            if filter_type != "all" and filter_type.lower() != label.lower():
                continue
            for nid, props in node_map.items():
                if len(added_node_ids) >= limit_nodes:
                    break
                full_id = f"{label}_{nid}"
                added_node_ids.add(full_id)

                label_text = props.get("name") or props.get("title") or nid
                sub_text = props.get("designation") or props.get("category") or props.get("industry") or label

                nodes.append({
                    "id": full_id,
                    "label": label_text,
                    "group": label,
                    "title": f"<b>{label}: {label_text}</b><br>{sub_text}",
                    "color": {
                        "background": colors.get(label, "#64748b"),
                        "border": "#ffffff",
                        "highlight": {"background": "#6366f1", "border": "#ffffff"}
                    },
                    "shape": "dot",
                    "size": 22 if label in ["Person", "Job"] else 16,
                    "font": {"color": "#f8fafc", "size": 13}
                })

        # Edges
        edge_id_counter = 1
        for r in self.relationships:
            source = f"{r['start_label']}_{r['start_id']}"
            target = f"{r['end_label']}_{r['end_id']}"

            if source in added_node_ids and target in added_node_ids:
                edges.append({
                    "id": f"e_{edge_id_counter}",
                    "from": source,
                    "to": target,
                    "label": r["type"],
                    "font": {"size": 9, "color": "#94a3b8", "align": "middle"},
                    "color": {"color": "rgba(255, 255, 255, 0.2)", "highlight": "#6366f1"},
                    "arrows": "to"
                })
                edge_id_counter += 1

        return {"nodes": nodes, "edges": edges}

    def get_dashboard_metrics(self):
        # Top skills by demand
        skill_counts = {}
        for r in self.relationships:
            if r["type"] == "HAS_SKILL" or r["type"] == "REQUIRES":
                sk_id = r["end_id"]
                skill_counts[sk_id] = skill_counts.get(sk_id, 0) + 1

        sorted_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:6]
        top_skills = [
            {
                "skill": self.nodes["Skill"].get(sk_id),
                "count": count
            }
            for sk_id, count in sorted_skills if self.nodes["Skill"].get(sk_id)
        ]

        # Top connected professionals
        person_degree = {}
        for r in self.relationships:
            if r["type"] == "KNOWS":
                p1, p2 = r["start_id"], r["end_id"]
                person_degree[p1] = person_degree.get(p1, 0) + 1
                person_degree[p2] = person_degree.get(p2, 0) + 1

        sorted_people = sorted(person_degree.items(), key=lambda x: x[1], reverse=True)[:5]
        top_connectors = [
            {
                "person": self.nodes["Person"].get(pid),
                "degree": degree
            }
            for pid, degree in sorted_people if self.nodes["Person"].get(pid)
        ]

        return {
            "counts": {
                "people": self.count_nodes("Person"),
                "skills": self.count_nodes("Skill"),
                "companies": self.count_nodes("Company"),
                "jobs": self.count_nodes("Job"),
                "certifications": self.count_nodes("Certification"),
                "relationships": self.count_relationships()
            },
            "top_skills": top_skills,
            "top_connectors": top_connectors
        }

# Global singleton mock instance
mock_graph = MockGraphEngine()
