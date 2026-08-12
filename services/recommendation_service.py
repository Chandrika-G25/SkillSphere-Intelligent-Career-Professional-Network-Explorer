import logging
from database.repository import GraphRepository

logger = logging.getLogger("SkillSphere.RecommendationService")

class RecommendationService:
    @staticmethod
    def get_job_recommendations(person_id, limit=10):
        """
        Multi-hop Graph Traversal:
        (Person)-[:HAS_SKILL]->(Skill)<-[:REQUIRES]-(Job)
        Ranks by skill overlap, match percentage, and company context.
        """
        return GraphRepository.recommend_jobs(person_id, limit=limit)

    @staticmethod
    def analyze_skill_gap(person_id, job_id):
        """
        Skill Gap Analysis:
        Compare (Person)-[:HAS_SKILL]->(Skill) with (Job)-[:REQUIRES]->(Skill).
        Find (Certification)-[:TEACHES]->(Missing Skill).
        """
        return GraphRepository.analyze_skill_gap(person_id, job_id)

    @staticmethod
    def get_friend_recommendations(person_id, limit=10):
        """
        Friend-of-Friend Graph Traversal:
        (Person)-[:KNOWS]->(Person)-[:KNOWS]->(Person)
        Excludes direct connections, ranks by mutual friends count & shared skills.
        """
        return GraphRepository.friend_recommendations(person_id, limit=limit)

    @staticmethod
    def explore_career_path(start_skill_id, target_skill_id):
        """
        Shortest Path Traversal:
        Finds shortest skill bridge sequence: (Skill)-[:RELATED_TO*..5]->(Skill).
        """
        return GraphRepository.shortest_path_skills(start_skill_id, target_skill_id)
