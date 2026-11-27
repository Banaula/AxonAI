import os
import requests
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Curated playlist / video references for core study topics
CURATED_EDUCATIONAL_VIDEOS: Dict[str, str] = {
    # Operating Systems
    "Operating System Functions, Types and Architecture": "https://www.youtube.com/watch?v=26QPDBe-NB8",
    "Dual Mode Operation and Kernel vs User Space": "https://www.youtube.com/watch?v=0kFZZWbswuY",
    "System Calls and OS Operations": "https://www.youtube.com/watch?v=lhToWeuWWfw",
    "Process Concept, States and Process Control Block (PCB)": "https://www.youtube.com/watch?v=OrM7nZcxXZU",
    "Process Scheduling and Schedulers (Long, Short, Medium term)": "https://www.youtube.com/watch?v=9g0DqO_V_20",
    "Inter-Process Communication (IPC) Mechanisms": "https://www.youtube.com/watch?v=d_kS_j_r1Yc",
    "CPU Scheduling Concepts and Criteria": "https://www.youtube.com/watch?v=EWkQD_NW_cQ",
    "Non-Preemptive Scheduling (FCFS, SJF)": "https://www.youtube.com/watch?v=zFnrUVqti3M",
    "Preemptive Scheduling (Round Robin, Priority, Multilevel Queue)": "https://www.youtube.com/watch?v=4y53iA_U0sE",
    "Critical Section Problem and Race Conditions": "https://www.youtube.com/watch?v=l_aWp_4P48g",
    "Peterson's Solution and Hardware Synchronization": "https://www.youtube.com/watch?v=kYJz2o_P0p8",
    "Semaphores and Classic Synchronization Problems": "https://www.youtube.com/watch?v=ukM_zzrIeXs",
    "Deadlock Characterization and Handling (Prevention, Avoidance - Banker's Algorithm)": "https://www.youtube.com/watch?v=T_T5Z1_mE5M",
    "Memory Management: Contiguous Allocation and Paging": "https://www.youtube.com/watch?v=pJ6qrCB8pZw",
    "Virtual Memory and Demand Paging": "https://www.youtube.com/watch?v=2qukM_qH1V8",

    # Database Management Systems
    "ER Modeling, Keys & Relational Schema Mapping": "https://www.youtube.com/watch?v=QpdhBUYk7Kk",
    "Relational Algebra & Advanced SQL Query Optimization": "https://www.youtube.com/watch?v=4YilEjkNPrQ",
    "Functional Dependencies & 1NF, 2NF, 3NF Normalization": "https://www.youtube.com/watch?v=5fs1hdOKb8c",
    "B-Trees, B+ Trees & Database Indexing Internals": "https://www.youtube.com/watch?v=aZjYr87r1b8",
    "ACID Properties, Transactions & Serializability": "https://www.youtube.com/watch?v=wXnS_n9X7z4",
    "Concurrency Control (2PL, Timestamp Ordering, Deadlocks)": "https://www.youtube.com/watch?v=W3Q_Cq3sO6Q",
    "Write-Ahead Logging (WAL) & ARIES Crash Recovery": "https://www.youtube.com/watch?v=1xN5jV0iK0A",

    # Computer Networks
    "OSI & TCP/IP Layered Architecture": "https://www.youtube.com/watch?v=vv4y_uOneC8",
    "TCP Congestion Control (Slow Start, Congestion Avoidance)": "https://www.youtube.com/watch?v=F27PLhn3W04",
    "Application Layer Protocols (DNS, HTTP/2, HTTP/3, TLS/HTTPS)": "https://www.youtube.com/watch?v=27r4Bzuj5OI",
    "Routing Algorithms (Dijkstra Link-State, Distance-Vector)": "https://www.youtube.com/watch?v=yfgxJkXb7mI",
    "Network Security, Firewalls, NAT & Symmetric/Asymmetric Crypto": "https://www.youtube.com/watch?v=jhXCTbFnK8o",

    # Data Structures & Algorithms
    "Asymptotic Notations (Big-O, Omega, Theta) & Master Theorem": "https://www.youtube.com/watch?v=FPu9Uld7W-E",
    "Arrays, Linked Lists, Stacks & Queues Implementations": "https://www.youtube.com/watch?v=wjI1WNcIntg",
    "Binary Search Trees, AVL Trees & Red-Black Tree Balancing": "https://www.youtube.com/watch?v=qH6yxkw0u78",
    "Graph Traversals (BFS, DFS) & Topological Sorting (Kahn)": "https://www.youtube.com/watch?v=pcKY4hjDrxk",
    "Dynamic Programming Foundations & Memoization / Tabulation": "https://www.youtube.com/watch?v=oBt53YbR9Kk",

    # System Design & Distributed Systems
    "Vertical vs Horizontal Scaling & Load Balancing Techniques": "https://www.youtube.com/watch?v=xpDnVSmNFX0",
    "Consistent Hashing & Distributed Caching (Redis/Memcached)": "https://www.youtube.com/watch?v=zaRkONvyGr8",
    "Database Sharding, Replication Strategies & Read Replicas": "https://www.youtube.com/watch?v=5faMjKuB9bc",
    "CAP Theorem, PACELC & Distributed Transactions (2PC/Saga)": "https://www.youtube.com/watch?v=k-Yaq8AHlFA",
    "Event-Driven Architectures, Message Queues (Kafka/RabbitMQ)": "https://www.youtube.com/watch?v=o43p2kJ_n2E"
}

def resolve_topic_video_resource(topic_name: str) -> str:
    """
    Resolves YouTube video resource for a topic:
    Uses YouTube Data API if YOUTUBE_API_KEY is configured in env,
    otherwise uses high-quality curated playlist/video database.
    """
    youtube_api_key = os.getenv("YOUTUBE_API_KEY")
    if youtube_api_key:
        try:
            url = "https://www.googleapis.com/youtube/v3/search"
            params = {
                "part": "snippet",
                "q": f"Computer Science {topic_name} lecture tutorial",
                "type": "video",
                "maxResults": 1,
                "key": youtube_api_key
            }
            res = requests.get(url, params=params, timeout=5)
            if res.status_code == 200:
                items = res.json().get("items", [])
                if items:
                    video_id = items[0]["id"]["videoId"]
                    return f"https://www.youtube.com/watch?v={video_id}"
        except Exception as e:
            logger.warning(f"YouTube API search failed: {e}. Falling back to curated playlist.")

    # Match curated catalog or fallback search link
    for key, video_url in CURATED_EDUCATIONAL_VIDEOS.items():
        if key.lower() in topic_name.lower() or topic_name.lower() in key.lower():
            return video_url

    # Precise subject search fallback
    clean_q = topic_name.replace(" ", "+")
    return f"https://www.youtube.com/results?search_query=Computer+Science+{clean_q}+Lecture"

def resolve_topic_pdf_resource(topic_name: str, topic_id: int) -> str:
    """Resolves local notes/study guide reference for the topic."""
    return f"notes:{topic_id}"

def resolve_tutor_chat_resource(topic_id: int) -> str:
    """Generates direct reference to Tutor Agent chat for this topic."""
    return f"tutor_chat:{topic_id}"

def resolve_practice_resource(topic_id: int) -> str:
    """Generates direct reference to Practice Question Bank for this topic."""
    return f"practice_bank:{topic_id}"
