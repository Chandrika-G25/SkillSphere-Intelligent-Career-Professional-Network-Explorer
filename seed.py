import random
import logging
import sys
from config import Config
from database.connection import db_manager
from database.mock_graph import mock_graph

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("SkillSphere.Seeder")

FIRST_NAMES = [
    "Alex", "Jordan", "Taylor", "Morgan", "Sam", "Chris", "Pat", "Riley", "Avery", "Dakota",
    "Priya", "Rahul", "Ananya", "Vikram", "Neha", "Arjun", "Kavya", "Siddharth", "Rohan", "Sneha",
    "Elena", "Mateo", "Sofia", "Lucas", "Isabella", "Gabriel", "Camila", "Diego", "Lucia", "Thiago",
    "Chen", "Wei", "Li", "Zhang", "Liu", "Min", "Ji-won", "Kenji", "Yuki", "Hana"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
    "Sharma", "Verma", "Patel", "Gupta", "Rao", "Nair", "Iyer", "Deshmukh", "Joshi", "Kulkarni",
    "Silva", "Santos", "Ferreira", "Oliveira", "Souza", "Hernandez", "Lopez", "Gonzalez", "Perez", "Sanchez",
    "Wang", "Li", "Zhang", "Chen", "Tanaka", "Saito", "Takahashi", "Kim", "Park", "Lee"
]

DESIGNATIONS = [
    "Software Engineer", "Senior Backend Engineer", "Full Stack Developer", "Data Scientist",
    "Machine Learning Engineer", "Cloud Architect", "DevOps Engineer", "Product Manager",
    "Frontend Developer", "AI Research Scientist", "Database Administrator", "Cybersecurity Specialist",
    "Systems Architect", "Solutions Architect", "Engineering Manager"
]

CITIES = [
    "San Francisco, CA", "New York, NY", "Seattle, WA", "Austin, TX", "Boston, MA",
    "Bengaluru, India", "London, UK", "Toronto, Canada", "Berlin, Germany", "Tokyo, Japan"
]

SKILL_CATALOG = [
    {"id": "python", "name": "Python", "category": "Programming Languages", "demand_score": 98},
    {"id": "javascript", "name": "JavaScript", "category": "Programming Languages", "demand_score": 95},
    {"id": "typescript", "name": "TypeScript", "category": "Programming Languages", "demand_score": 92},
    {"id": "java", "name": "Java", "category": "Programming Languages", "demand_score": 88},
    {"id": "golang", "name": "Go", "category": "Programming Languages", "demand_score": 85},
    {"id": "sql", "name": "SQL", "category": "Databases", "demand_score": 90},
    {"id": "neo4j", "name": "Neo4j / Cypher", "category": "Databases", "demand_score": 94},
    {"id": "postgres", "name": "PostgreSQL", "category": "Databases", "demand_score": 89},
    {"id": "mongodb", "name": "MongoDB", "category": "Databases", "demand_score": 82},
    {"id": "redis", "name": "Redis", "category": "Databases", "demand_score": 86},
    {"id": "flask", "name": "Flask", "category": "Web Frameworks", "demand_score": 84},
    {"id": "fastapi", "name": "FastAPI", "category": "Web Frameworks", "demand_score": 91},
    {"id": "react", "name": "React", "category": "Frontend Frameworks", "demand_score": 96},
    {"id": "vue", "name": "Vue.js", "category": "Frontend Frameworks", "demand_score": 80},
    {"id": "nextjs", "name": "Next.js", "category": "Frontend Frameworks", "demand_score": 93},
    {"id": "docker", "name": "Docker", "category": "DevOps & Cloud", "demand_score": 95},
    {"id": "kubernetes", "name": "Kubernetes", "category": "DevOps & Cloud", "demand_score": 93},
    {"id": "aws", "name": "AWS Cloud", "category": "DevOps & Cloud", "demand_score": 97},
    {"id": "gcp", "name": "Google Cloud", "category": "DevOps & Cloud", "demand_score": 89},
    {"id": "terraform", "name": "Terraform", "category": "DevOps & Cloud", "demand_score": 87},
    {"id": "machine_learning", "name": "Machine Learning", "category": "AI & Data Science", "demand_score": 99},
    {"id": "deep_learning", "name": "Deep Learning", "category": "AI & Data Science", "demand_score": 96},
    {"id": "llm", "name": "Large Language Models", "category": "AI & Data Science", "demand_score": 100},
    {"id": "rag", "name": "Retrieval-Augmented Gen (RAG)", "category": "AI & Data Science", "demand_score": 98},
    {"id": "langchain", "name": "LangChain", "category": "AI & Data Science", "demand_score": 92},
    {"id": "rest_api", "name": "RESTful API Design", "category": "Architecture", "demand_score": 91},
    {"id": "graphql", "name": "GraphQL", "category": "Architecture", "demand_score": 83},
    {"id": "microservices", "name": "Microservices Architecture", "category": "Architecture", "demand_score": 94},
    {"id": "graph_databases", "name": "Graph Databases", "category": "Databases", "demand_score": 95},
    {"id": "system_design", "name": "Distributed System Design", "category": "Architecture", "demand_score": 97}
]

COMPANIES = [
    {"id": "comp_1", "name": "Wexa AI", "industry": "Artificial Intelligence", "headquarters": "San Francisco, CA"},
    {"id": "comp_2", "name": "CognoDB Labs", "industry": "Database Infrastructure", "headquarters": "New York, NY"},
    {"id": "comp_3", "name": "GraphScale Corp", "industry": "Enterprise Analytics", "headquarters": "Austin, TX"},
    {"id": "comp_4", "name": "Nexus Dynamics", "industry": "Cloud Computing", "headquarters": "Seattle, WA"},
    {"id": "comp_5", "name": "Apex Cybernetics", "industry": "AI Research", "headquarters": "Boston, MA"},
    {"id": "comp_6", "name": "Vortex Systems", "industry": "FinTech", "headquarters": "London, UK"},
    {"id": "comp_7", "name": "Hyperion Data", "industry": "Big Data Platforms", "headquarters": "Toronto, Canada"},
    {"id": "comp_8", "name": "Quantum Stack", "industry": "Developer Tools", "headquarters": "Berlin, Germany"},
    {"id": "comp_9", "name": "Aether AI", "industry": "Generative AI", "headquarters": "San Francisco, CA"},
    {"id": "comp_10", "name": "Pulse Networks", "industry": "Cybersecurity", "headquarters": "Bengaluru, India"},
    {"id": "comp_11", "name": "Veritas Cloud", "industry": "Cloud Security", "headquarters": "Seattle, WA"},
    {"id": "comp_12", "name": "OmniGraph", "industry": "Graph Intelligence", "headquarters": "New York, NY"},
    {"id": "comp_13", "name": "Starlight Interactive", "industry": "SaaS Platform", "headquarters": "Austin, TX"},
    {"id": "comp_14", "name": "BioGen AI", "industry": "HealthTech", "headquarters": "Boston, MA"},
    {"id": "comp_15", "name": "Titanium Security", "industry": "Enterprise Security", "headquarters": "San Francisco, CA"},
    {"id": "comp_16", "name": "NeuralStream", "industry": "Streaming Analytics", "headquarters": "Seattle, WA"},
    {"id": "comp_17", "name": "Aegis Software", "industry": "DevSecOps", "headquarters": "Toronto, Canada"},
    {"id": "comp_18", "name": "InnovateX", "industry": "Venture Studio", "headquarters": "London, UK"},
    {"id": "comp_19", "name": "Zenith Cloud", "industry": "Infrastructure", "headquarters": "Tokyo, Japan"},
    {"id": "comp_20", "name": "CyberPulse", "industry": "Network Operations", "headquarters": "Bengaluru, India"}
]

CERTIFICATIONS = [
    {"id": "cert_1", "title": "Certified Neo4j Professional", "provider": "Neo4j GraphAcademy", "teaches": "neo4j"},
    {"id": "cert_2", "title": "AWS Certified Solutions Architect", "provider": "Amazon Web Services", "teaches": "aws"},
    {"id": "cert_3", "title": "CKA: Certified Kubernetes Administrator", "provider": "Linux Foundation", "teaches": "kubernetes"},
    {"id": "cert_4", "title": "TensorFlow Developer Certificate", "provider": "Google", "teaches": "deep_learning"},
    {"id": "cert_5", "title": "Generative AI & LLM Engineer", "provider": "DeepLearning.AI", "teaches": "llm"},
    {"id": "cert_6", "title": "HashiCorp Certified Terraform Associate", "provider": "HashiCorp", "teaches": "terraform"},
    {"id": "cert_7", "title": "PostgreSQL Certified Specialist", "provider": "EnterpriseDB", "teaches": "postgres"},
    {"id": "cert_8", "title": "Professional Cloud Architect", "provider": "Google Cloud", "teaches": "gcp"},
    {"id": "cert_9", "title": "FastAPI Web Specialist", "provider": "Python Software Foundation", "teaches": "fastapi"},
    {"id": "cert_10", "title": "RAG Applications Architecture", "provider": "Pinecone Academy", "teaches": "rag"},
    {"id": "cert_11", "title": "React Professional Developer", "provider": "Meta", "teaches": "react"},
    {"id": "cert_12", "title": "Docker Certified Associate", "provider": "Docker Inc.", "teaches": "docker"},
    {"id": "cert_13", "title": "Graph Database Specialist", "provider": "Wexa AI / CognoDB", "teaches": "graph_databases"},
    {"id": "cert_14", "title": "Distributed Systems Engineer", "provider": "MIT OpenCourseWare", "teaches": "system_design"},
    {"id": "cert_15", "title": "Microservices Master Certification", "provider": "Coursera", "teaches": "microservices"},
    {"id": "cert_16", "title": "Python for Data Science & AI", "provider": "IBM", "teaches": "python"},
    {"id": "cert_17", "title": "TypeScript Enterprise Engineer", "provider": "Microsoft", "teaches": "typescript"},
    {"id": "cert_18", "title": "Redis Certified Developer", "provider": "Redis University", "teaches": "redis"},
    {"id": "cert_19", "title": "LangChain Production Architect", "provider": "LangChain Academy", "teaches": "langchain"},
    {"id": "cert_20", "title": "GraphQL Developer Associate", "provider": "Apollo GraphQL", "teaches": "graphql"}
]

JOB_TITLES = [
    "Senior Graph Database Architect", "Lead AI Engineer", "Staff Cloud Infrastructure Engineer",
    "Principal Full Stack Developer", "Machine Learning Specialist", "DevOps & SRE Engineer",
    "Senior Python Developer", "LLM Systems Specialist", "Data Engineer - Graph Platforms",
    "Frontend Tech Lead"
]

def seed_database():
    logger.info("Starting Programmatic Data Seeder for SkillSphere...")

    # Clear Mock Graph
    mock_graph.clear()

    # Create 30 Skills
    skills = SKILL_CATALOG
    for sk in skills:
        mock_graph.add_node("Skill", sk["id"], sk)
    logger.info(f"Created {len(skills)} Skill nodes.")

    # Create Related Skill Edges (Skill -> RELATED_TO -> Skill)
    skill_relations = [
        ("python", "flask"), ("python", "fastapi"), ("python", "machine_learning"), ("python", "langchain"),
        ("javascript", "typescript"), ("javascript", "react"), ("javascript", "vue"), ("javascript", "nextjs"),
        ("typescript", "react"), ("typescript", "nextjs"), ("react", "graphql"),
        ("sql", "postgres"), ("sql", "graph_databases"), ("neo4j", "graph_databases"),
        ("docker", "kubernetes"), ("docker", "terraform"), ("aws", "terraform"), ("aws", "kubernetes"), ("aws", "gcp"),
        ("machine_learning", "deep_learning"), ("deep_learning", "llm"), ("llm", "rag"), ("llm", "langchain"),
        ("rest_api", "microservices"), ("microservices", "system_design"), ("graph_databases", "system_design"),
        ("postgres", "redis"), ("fastapi", "rest_api"), ("flask", "rest_api")
    ]
    for s1, s2 in skill_relations:
        mock_graph.add_relationship("Skill", s1, "RELATED_TO", "Skill", s2)
        mock_graph.add_relationship("Skill", s2, "RELATED_TO", "Skill", s1)
    logger.info(f"Created {len(skill_relations)*2} RELATED_TO skill relationships.")

    # Create 20 Companies
    companies = COMPANIES
    for comp in companies:
        mock_graph.add_node("Company", comp["id"], comp)
    logger.info(f"Created {len(companies)} Company nodes.")

    # Create 20 Certifications
    certs = CERTIFICATIONS
    for cert in certs:
        mock_graph.add_node("Certification", cert["id"], {
            "title": cert["title"],
            "provider": cert["provider"]
        })
        # TEACHES relationship
        mock_graph.add_relationship("Certification", cert["id"], "TEACHES", "Skill", cert["teaches"])
    logger.info(f"Created {len(certs)} Certification nodes & TEACHES relationships.")

    # Create 50 Jobs & Company POSTED Job relationships
    jobs = []
    for i in range(1, 51):
        job_id = f"job_{i}"
        comp = random.choice(companies)
        title = f"{random.choice(JOB_TITLES)}"
        salary = f"${random.randint(120, 240)},000 / yr"
        exp_req = random.randint(2, 8)
        location = comp["headquarters"]

        job_data = {
            "id": job_id,
            "title": title,
            "salary": salary,
            "location": location,
            "experience_required": exp_req
        }
        mock_graph.add_node("Job", job_id, job_data)
        mock_graph.add_relationship("Company", comp["id"], "POSTED", "Job", job_id)
        jobs.append(job_data)

        # Job REQUIRES 3-6 Skills
        req_skills = random.sample(skills, random.randint(3, 6))
        for sk in req_skills:
            mock_graph.add_relationship("Job", job_id, "REQUIRES", "Skill", sk["id"])
    logger.info(f"Created 50 Job nodes & POSTED / REQUIRES relationships.")

    # Create 100 Professionals (Person)
    people = []
    used_emails = set()
    for i in range(1, 101):
        pid = f"person_{i}"
        fn = random.choice(FIRST_NAMES)
        ln = random.choice(LAST_NAMES)
        name = f"{fn} {ln}"
        email = f"{fn.lower()}.{ln.lower()}{i}@example.com"
        exp = random.randint(1, 15)
        city = random.choice(CITIES)
        desig = random.choice(DESIGNATIONS)

        person_data = {
            "id": pid,
            "name": name,
            "email": email,
            "experience": exp,
            "city": city,
            "designation": desig
        }
        mock_graph.add_node("Person", pid, person_data)
        people.append(person_data)

        # WORKS_AT relationship
        comp = random.choice(companies)
        mock_graph.add_relationship("Person", pid, "WORKS_AT", "Company", comp["id"])

        # HAS_SKILL (3 to 7 skills per person)
        p_skills = random.sample(skills, random.randint(3, 7))
        for sk in p_skills:
            mock_graph.add_relationship("Person", pid, "HAS_SKILL", "Skill", sk["id"])

        # EARNED certification (0 to 3 certs)
        if random.random() > 0.4:
            p_certs = random.sample(certs, random.randint(1, 3))
            for c in p_certs:
                mock_graph.add_relationship("Person", pid, "EARNED", "Certification", c["id"])

    logger.info("Created 100 Person nodes with WORKS_AT, HAS_SKILL, EARNED relationships.")

    # Create 400+ KNOWS relationships between professionals (social graph)
    knows_count = 0
    for p in people:
        pid = p["id"]
        # Connect each person to 4-8 other professionals
        target_peers = random.sample(people, random.randint(4, 8))
        for peer in target_peers:
            if peer["id"] != pid:
                mock_graph.add_relationship("Person", pid, "KNOWS", "Person", peer["id"])
                knows_count += 1
    logger.info(f"Created {knows_count} KNOWS relationships among professionals.")

    total_rel = mock_graph.count_relationships()
    logger.info(f"Total Graph Relationships in Mock Engine: {total_rel}")

    # Now if live CognoDB Cloud connection is active, push data to CognoDB Cloud!
    if not db_manager.is_mock_mode():
        logger.info("CognoDB Cloud connection detected. Pushing schema, constraints, and data to live instance...")
        try:
            # Wipe existing live graph safely
            db_manager.execute_write_transaction("MATCH (n) DETACH DELETE n")

            # Seed nodes
            for sk in skills:
                db_manager.execute_write_transaction(
                    "CREATE (s:Skill {id: $id, name: $name, category: $category, demand_score: $demand_score})",
                    sk
                )

            for comp in companies:
                db_manager.execute_write_transaction(
                    "CREATE (c:Company {id: $id, name: $name, industry: $industry, headquarters: $headquarters})",
                    comp
                )

            for cert in certs:
                db_manager.execute_write_transaction(
                    "CREATE (c:Certification {id: $id, title: $title, provider: $provider})",
                    {"id": cert["id"], "title": cert["title"], "provider": cert["provider"]}
                )
                db_manager.execute_write_transaction(
                    "MATCH (c:Certification {id: $cid}), (s:Skill {id: $sid}) CREATE (c)-[:TEACHES]->(s)",
                    {"cid": cert["id"], "sid": cert["teaches"]}
                )

            for s1, s2 in skill_relations:
                db_manager.execute_write_transaction(
                    "MATCH (s1:Skill {id: $s1}), (s2:Skill {id: $s2}) CREATE (s1)-[:RELATED_TO]->(s2)",
                    {"s1": s1, "s2": s2}
                )

            for p in people:
                db_manager.execute_write_transaction(
                    "CREATE (p:Person {id: $id, name: $name, email: $email, experience: $experience, city: $city, designation: $designation})",
                    p
                )

            # Seed person relationships from mock engine
            for r in mock_graph.relationships:
                if r["start_label"] == "Person" and r["type"] == "WORKS_AT":
                    db_manager.execute_write_transaction(
                        "MATCH (p:Person {id: $pid}), (c:Company {id: $cid}) CREATE (p)-[:WORKS_AT]->(c)",
                        {"pid": r["start_id"], "cid": r["end_id"]}
                    )
                elif r["start_label"] == "Person" and r["type"] == "HAS_SKILL":
                    db_manager.execute_write_transaction(
                        "MATCH (p:Person {id: $pid}), (s:Skill {id: $sid}) CREATE (p)-[:HAS_SKILL]->(s)",
                        {"pid": r["start_id"], "sid": r["end_id"]}
                    )
                elif r["start_label"] == "Person" and r["type"] == "EARNED":
                    db_manager.execute_write_transaction(
                        "MATCH (p:Person {id: $pid}), (c:Certification {id: $cid}) CREATE (p)-[:EARNED]->(c)",
                        {"pid": r["start_id"], "cid": r["end_id"]}
                    )
                elif r["type"] == "KNOWS":
                    db_manager.execute_write_transaction(
                        "MATCH (p1:Person {id: $p1}), (p2:Person {id: $p2}) CREATE (p1)-[:KNOWS]->(p2)",
                        {"p1": r["start_id"], "p2": r["end_id"]}
                    )

            for j in jobs:
                db_manager.execute_write_transaction(
                    "CREATE (j:Job {id: $id, title: $title, salary: $salary, location: $location, experience_required: $experience_required})",
                    j
                )

            for r in mock_graph.relationships:
                if r["start_label"] == "Company" and r["type"] == "POSTED":
                    db_manager.execute_write_transaction(
                        "MATCH (c:Company {id: $cid}), (j:Job {id: $jid}) CREATE (c)-[:POSTED]->(j)",
                        {"cid": r["start_id"], "jid": r["end_id"]}
                    )
                elif r["start_label"] == "Job" and r["type"] == "REQUIRES":
                    db_manager.execute_write_transaction(
                        "MATCH (j:Job {id: $jid}), (s:Skill {id: $sid}) CREATE (j)-[:REQUIRES]->(s)",
                        {"jid": r["start_id"], "sid": r["end_id"]}
                    )

            logger.info("Successfully seeded live CognoDB Cloud instance!")

        except Exception as e:
            logger.error(f"Error seeding CognoDB Cloud: {e}")

    logger.info("Database Seeding Completed Successfully! SkillSphere is ready.")

if __name__ == "__main__":
    seed_database()
