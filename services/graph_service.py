import logging
from database.repository import GraphRepository
from database.mock_graph import mock_graph

logger = logging.getLogger("SkillSphere.GraphService")

class GraphService:
    @staticmethod
    def get_dashboard_summary():
        counts = GraphRepository.get_counts()
        metrics = mock_graph.get_dashboard_metrics()
        return {
            "counts": counts,
            "top_skills": metrics.get("top_skills", []),
            "top_connectors": metrics.get("top_connectors", [])
        }

    @staticmethod
    def get_people_directory(query=None, designation=None, city=None, page=1, per_page=12):
        raw_people = GraphRepository.get_all_people(query=query, designation=designation, city=city, limit=200)
        total = len(raw_people)
        start = (page - 1) * per_page
        end = start + per_page
        paginated_raw = raw_people[start:end]

        enriched_people = []
        for p in paginated_raw:
            details = GraphRepository.get_person_details(p["id"])
            if details:
                enriched_people.append({
                    "person": p,
                    "company": details.get("company"),
                    "skills": details.get("skills", []),
                    "connections_count": len(details.get("connections", []))
                })
            else:
                enriched_people.append({
                    "person": p,
                    "company": None,
                    "skills": [],
                    "connections_count": 0
                })

        return {
            "people": enriched_people,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": max(1, (total + per_page - 1) // per_page)
        }

    @staticmethod
    def get_person_profile(person_id):
        return GraphRepository.get_person_details(person_id)

    @staticmethod
    def get_all_skills():
        return list(mock_graph.nodes["Skill"].values())

    @staticmethod
    def get_all_jobs():
        jobs_list = []
        for jid, j in mock_graph.nodes["Job"].items():
            comp = None
            for r in mock_graph.relationships:
                if r["start_label"] == "Company" and r["type"] == "POSTED" and r["end_id"] == jid:
                    comp = mock_graph.nodes["Company"].get(r["start_id"])
                    break
            req_skills = [
                mock_graph.nodes["Skill"].get(r["end_id"])
                for r in mock_graph.relationships
                if r["start_label"] == "Job" and r["start_id"] == jid and r["type"] == "REQUIRES"
            ]
            jobs_list.append({
                "job": j,
                "company": comp,
                "required_skills": [s for s in req_skills if s]
            })
        return jobs_list

    @staticmethod
    def get_network_visualization(filter_type="all", limit=80):
        return GraphRepository.get_visualizer_graph(filter_type=filter_type, limit_nodes=limit)
