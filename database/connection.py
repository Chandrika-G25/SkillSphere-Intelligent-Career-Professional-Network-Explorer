import logging
from neo4j import GraphDatabase, exceptions
from config import Config
from database.mock_graph import mock_graph

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SkillSphere.Database")

class DatabaseManager:
    """
    Database Connection Manager using official Neo4j Python Driver for CognoDB Cloud.
    Manages connection pooling, verification, and seamless fallback to mock graph engine.
    """
    _instance = None
    _driver = None
    _is_mock_fallback = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        uri = Config.COGNODB_URI
        user = Config.COGNODB_USER
        password = Config.COGNODB_PASSWORD

        if not uri or not password:
            logger.info("CognoDB credentials not specified in .env. Initializing local Mock Graph Engine.")
            self._is_mock_fallback = True
            return

        try:
            logger.info(f"Connecting to CognoDB Cloud at {uri}...")
            self._driver = GraphDatabase.driver(
                uri,
                auth=(user, password),
                max_connection_lifetime=30 * 60,
                max_connection_pool_size=50,
                connection_acquisition_timeout=5.0
            )
            # Verify connectivity
            self._driver.verify_connectivity()
            logger.info("Successfully connected to CognoDB Cloud via Bolt protocol!")
            self._is_mock_fallback = False
        except Exception as e:
            logger.warning(f"Unable to connect to CognoDB Cloud ({e}). Falling back to local Mock Graph Engine.")
            self._driver = None
            self._is_mock_fallback = True

    def is_mock_mode(self):
        return self._is_mock_fallback or self._driver is None

    def execute_query(self, query, parameters=None, database_=None):
        """
        Executes a Cypher query with parameters against CognoDB Cloud.
        """
        if self.is_mock_mode():
            raise RuntimeError("Database is running in local mock fallback mode.")

        parameters = parameters or {}
        with self._driver.session(database=database_) as session:
            result = session.run(query, parameters)
            return [record.data() for record in result]

    def execute_write_transaction(self, query, parameters=None):
        """
        Executes a transactional write operation against CognoDB Cloud.
        """
        if self.is_mock_mode():
            raise RuntimeError("Database is running in local mock fallback mode.")

        parameters = parameters or {}
        def _tx_op(tx):
            res = tx.run(query, parameters)
            return [r.data() for r in res]

        with self._driver.session() as session:
            return session.execute_write(_tx_op)

    def close(self):
        if self._driver:
            self._driver.close()
            logger.info("CognoDB Cloud connection driver closed.")

db_manager = DatabaseManager()
