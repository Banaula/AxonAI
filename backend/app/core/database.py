import socket
import logging
from urllib.parse import urlparse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

logger = logging.getLogger("axonai.database")

connect_args = {
    "connect_timeout": 10,
}

# Auto-resolve IPv4 for cloud databases (e.g. Neon, AWS RDS) on Windows to prevent 60s+ IPv6 SYN timeouts
try:
    parsed = urlparse(settings.SQLALCHEMY_DATABASE_URI)
    db_host = parsed.hostname
    db_port = parsed.port or 5432
    if db_host and db_host not in ("localhost", "127.0.0.1", "db") and not db_host.replace(".", "").isdigit():
        ipv4_infos = socket.getaddrinfo(db_host, db_port, socket.AF_INET)
        if ipv4_infos:
            connect_args["hostaddr"] = ipv4_infos[0][4][0]
            logger.info(f"Database host {db_host} bound to IPv4 {connect_args['hostaddr']}")
except Exception as e:
    logger.warning(f"Could not resolve explicit IPv4 for {settings.SQLALCHEMY_DATABASE_URI}: {e}")

engine = create_engine(
    settings.SQLALCHEMY_DATABASE_URI,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=10,
    max_overflow=20,
    connect_args=connect_args,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
