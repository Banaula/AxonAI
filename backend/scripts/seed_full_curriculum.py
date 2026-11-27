import os
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models.syllabus import Subject, Topic, Question

SUBJECTS_DATA = [
    {
        "name": "Operating Systems",
        "code": "CS-301",
        "description": "Core systems engineering: kernel architecture, process concurrency, virtual memory, scheduling, and file systems.",
        "icon": "💻",
        "units": [
            {
                "unit": "Unit 1: OS Principles & Architecture",
                "topics": [
                    {"name": "OS Architecture & Dual Mode Operations", "order_index": 1, "prereq": None},
                    {"name": "System Calls, Traps and Interrupt Handling", "order_index": 2, "prereq": "OS Architecture & Dual Mode Operations"},
                ]
            },
            {
                "unit": "Unit 2: Process & Thread Management",
                "topics": [
                    {"name": "Process Control Block & Context Switching", "order_index": 3, "prereq": "System Calls, Traps and Interrupt Handling"},
                    {"name": "CPU Scheduling Algorithms (FCFS, SJF, RR, Priority)", "order_index": 4, "prereq": "Process Control Block & Context Switching"},
                    {"name": "Inter-Process Communication & Synchronization (Semaphores, Mutex)", "order_index": 5, "prereq": "Process Control Block & Context Switching"},
                ]
            },
            {
                "unit": "Unit 3: Deadlocks & Memory Management",
                "topics": [
                    {"name": "Deadlock Characterization, Prevention & Banker's Algorithm", "order_index": 6, "prereq": "Inter-Process Communication & Synchronization (Semaphores, Mutex)"},
                    {"name": "Virtual Memory, Paging, Segmentation and TLB", "order_index": 7, "prereq": "Deadlock Characterization, Prevention & Banker's Algorithm"},
                    {"name": "Page Replacement Algorithms (FIFO, LRU, Optimal)", "order_index": 8, "prereq": "Virtual Memory, Paging, Segmentation and TLB"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "OS Architecture & Dual Mode Operations",
                "text": "Which mechanism enables the CPU to transition from user mode to kernel mode safely?",
                "options": ["Software interrupt / System call", "Direct register write", "Modifying program counter directly", "DMA Transfer"],
                "correct_answer": "Software interrupt / System call",
                "difficulty": "easy"
            },
            {
                "topic_name": "OS Architecture & Dual Mode Operations",
                "text": "What happens if a user program attempts to execute a privileged instruction in user mode?",
                "options": ["A CPU trap is generated and OS handles the fault", "The CPU ignores the instruction", "The machine immediately reboots", "The instruction executes normally"],
                "correct_answer": "A CPU trap is generated and OS handles the fault",
                "difficulty": "medium"
            },
            {
                "topic_name": "Process Control Block & Context Switching",
                "text": "Which of the following is NOT typically stored in a Process Control Block (PCB)?",
                "options": ["Bootstrap loader executable", "Program Counter", "CPU Registers and state", "Memory management information"],
                "correct_answer": "Bootstrap loader executable",
                "difficulty": "easy"
            },
            {
                "topic_name": "Process Control Block & Context Switching",
                "text": "Why is context switching considered an overhead for operating systems?",
                "options": ["The CPU does not perform any useful user work during switching", "It corrupts the file allocation table", "It requires complete cold reboot", "It clears disk cache"],
                "correct_answer": "The CPU does not perform any useful user work during switching",
                "difficulty": "medium"
            },
            {
                "topic_name": "CPU Scheduling Algorithms (FCFS, SJF, RR, Priority)",
                "text": "Which scheduling algorithm minimizes the average waiting time for a given set of processes?",
                "options": ["Shortest Job First (SJF)", "First Come First Served (FCFS)", "Round Robin (RR)", "Priority Scheduling without preemption"],
                "correct_answer": "Shortest Job First (SJF)",
                "difficulty": "medium"
            },
            {
                "topic_name": "Virtual Memory, Paging, Segmentation and TLB",
                "text": "What is the primary function of the Translation Lookaside Buffer (TLB)?",
                "options": ["Cache virtual-to-physical address translations", "Store user process binaries", "Manage I/O bus queues", "Hold interrupt vectors"],
                "correct_answer": "Cache virtual-to-physical address translations",
                "difficulty": "medium"
            }
        ]
    },
    {
        "name": "Database Management Systems",
        "code": "CS-302",
        "description": "Relational calculus, SQL optimization, schema normalization, indexing structures, and ACID transaction recovery.",
        "icon": "🗄️",
        "units": [
            {
                "unit": "Unit 1: Data Modeling & Relational Algebra",
                "topics": [
                    {"name": "ER Modeling, Keys & Relational Schema Mapping", "order_index": 1, "prereq": None},
                    {"name": "Relational Algebra & Advanced SQL Query Optimization", "order_index": 2, "prereq": "ER Modeling, Keys & Relational Schema Mapping"},
                ]
            },
            {
                "unit": "Unit 2: Normalization & Schema Design",
                "topics": [
                    {"name": "Functional Dependencies & 1NF, 2NF, 3NF Normalization", "order_index": 3, "prereq": "Relational Algebra & Advanced SQL Query Optimization"},
                    {"name": "Boyce-Codd Normal Form (BCNF) & Lossless Decomposition", "order_index": 4, "prereq": "Functional Dependencies & 1NF, 2NF, 3NF Normalization"},
                ]
            },
            {
                "unit": "Unit 3: Storage, Indexing & Transaction Processing",
                "topics": [
                    {"name": "Storage Engines, B-Trees and B+ Tree Indexing", "order_index": 5, "prereq": "Boyce-Codd Normal Form (BCNF) & Lossless Decomposition"},
                    {"name": "ACID Properties & Transaction Schedules (Serializability)", "order_index": 6, "prereq": "Storage Engines, B-Trees and B+ Tree Indexing"},
                    {"name": "Concurrency Control (Two-Phase Locking & Timestamp Ordering)", "order_index": 7, "prereq": "ACID Properties & Transaction Schedules (Serializability)"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "ER Modeling, Keys & Relational Schema Mapping",
                "text": "What distinguishes a Primary Key from a Unique Key in standard SQL?",
                "options": ["Primary Key cannot contain NULL values, whereas Unique Key allows NULLs", "Unique Key creates a clustered index automatically", "Primary Key only applies to numeric columns", "There is no functional difference"],
                "correct_answer": "Primary Key cannot contain NULL values, whereas Unique Key allows NULLs",
                "difficulty": "easy"
            },
            {
                "topic_name": "Functional Dependencies & 1NF, 2NF, 3NF Normalization",
                "text": "A relation is in Second Normal Form (2NF) if and only if it is in 1NF and:",
                "options": ["Every non-prime attribute is fully functionally dependent on every candidate key", "It contains no transitive dependencies", "Every determinant is a candidate key", "It has no multi-valued attributes"],
                "correct_answer": "Every non-prime attribute is fully functionally dependent on every candidate key",
                "difficulty": "medium"
            },
            {
                "topic_name": "Storage Engines, B-Trees and B+ Tree Indexing",
                "text": "Why are B+ Trees favored over binary search trees for disk-based database indexes?",
                "options": ["High fanout minimizes the number of expensive disk I/O operations", "B+ Trees hold all records in RAM", "They require zero maintenance during insertions", "Binary search trees cannot store integers"],
                "correct_answer": "High fanout minimizes the number of expensive disk I/O operations",
                "difficulty": "medium"
            },
            {
                "topic_name": "ACID Properties & Transaction Schedules (Serializability)",
                "text": "In database transactions, which ACID property ensures that committed transactions survive subsequent system crashes?",
                "options": ["Durability", "Atomicity", "Consistency", "Isolation"],
                "correct_answer": "Durability",
                "difficulty": "easy"
            },
            {
                "topic_name": "Concurrency Control (Two-Phase Locking & Timestamp Ordering)",
                "text": "What does the Growing Phase in Strict Two-Phase Locking (2PL) signify?",
                "options": ["Locks can only be acquired, none can be released", "Database files expand in storage", "Transactions release all locks", "Deadlock detection runs continuously"],
                "correct_answer": "Locks can only be acquired, none can be released",
                "difficulty": "hard"
            }
        ]
    },
    {
        "name": "Computer Networks",
        "code": "CS-303",
        "description": "Layered protocol stacks, packet routing algorithms, TCP reliable flow control, socket programming, and network security.",
        "icon": "🌐",
        "units": [
            {
                "unit": "Unit 1: Foundations & Physical/Data Link",
                "topics": [
                    {"name": "OSI & TCP/IP Layered Architecture", "order_index": 1, "prereq": None},
                    {"name": "Framing, Error Detection (CRC) & MAC Protocols (CSMA/CD)", "order_index": 2, "prereq": "OSI & TCP/IP Layered Architecture"},
                ]
            },
            {
                "unit": "Unit 2: Network Layer & Routing",
                "topics": [
                    {"name": "IPv4 / IPv6 Addressing, Subnetting & CIDR", "order_index": 3, "prereq": "Framing, Error Detection (CRC) & MAC Protocols (CSMA/CD)"},
                    {"name": "Routing Algorithms (Distance Vector, Link State, OSPF, BGP)", "order_index": 4, "prereq": "IPv4 / IPv6 Addressing, Subnetting & CIDR"},
                ]
            },
            {
                "unit": "Unit 3: Transport & Application Layers",
                "topics": [
                    {"name": "TCP vs UDP: 3-Way Handshake & Flow Control (Sliding Window)", "order_index": 5, "prereq": "Routing Algorithms (Distance Vector, Link State, OSPF, BGP)"},
                    {"name": "TCP Congestion Control (Slow Start, Congestion Avoidance)", "order_index": 6, "prereq": "TCP vs UDP: 3-Way Handshake & Flow Control (Sliding Window)"},
                    {"name": "Application Layer Protocols (DNS, HTTP/2, HTTP/3, TLS/HTTPS)", "order_index": 7, "prereq": "TCP Congestion Control (Slow Start, Congestion Avoidance)"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "OSI & TCP/IP Layered Architecture",
                "text": "Which OSI layer is responsible for end-to-end reliable data delivery, error recovery, and flow control?",
                "options": ["Transport Layer", "Network Layer", "Data Link Layer", "Session Layer"],
                "correct_answer": "Transport Layer",
                "difficulty": "easy"
            },
            {
                "topic_name": "IPv4 / IPv6 Addressing, Subnetting & CIDR",
                "text": "How many usable host IP addresses are available in a subnet with a /28 mask?",
                "options": ["14", "16", "30", "12"],
                "correct_answer": "14",
                "difficulty": "medium"
            },
            {
                "topic_name": "TCP vs UDP: 3-Way Handshake & Flow Control (Sliding Window)",
                "text": "What flags are exchanged in order during a standard TCP connection establishment?",
                "options": ["SYN -> SYN-ACK -> ACK", "ACK -> SYN -> ACK", "SYN -> ACK -> DATA", "RST -> SYN -> ACK"],
                "correct_answer": "SYN -> SYN-ACK -> ACK",
                "difficulty": "easy"
            },
            {
                "topic_name": "TCP Congestion Control (Slow Start, Congestion Avoidance)",
                "text": "During TCP Slow Start, how does the Congestion Window (cwnd) grow upon receiving each ACK?",
                "options": ["It increases exponentially per RTT (doubles each RTT)", "It increases linearly by 1 MSS per RTT", "It remains constant", "It decreases by half"],
                "correct_answer": "It increases exponentially per RTT (doubles each RTT)",
                "difficulty": "medium"
            },
            {
                "topic_name": "Application Layer Protocols (DNS, HTTP/2, HTTP/3, TLS/HTTPS)",
                "text": "What fundamental transport layer change differentiates HTTP/3 from HTTP/2?",
                "options": ["HTTP/3 uses QUIC over UDP instead of TCP", "HTTP/3 uses raw Ethernet frames", "HTTP/3 replaces JSON with XML", "HTTP/3 disables TLS encryption"],
                "correct_answer": "HTTP/3 uses QUIC over UDP instead of TCP",
                "difficulty": "hard"
            }
        ]
    },
    {
        "name": "Data Structures & Algorithms",
        "code": "CS-304",
        "description": "Algorithmic complexity, self-balancing search trees, graph theory, greedy heuristics, and dynamic programming paradigms.",
        "icon": "⚡",
        "units": [
            {
                "unit": "Unit 1: Linear Structures & Asymptotics",
                "topics": [
                    {"name": "Asymptotic Notations (Big-O, Omega, Theta) & Master Theorem", "order_index": 1, "prereq": None},
                    {"name": "Arrays, Linked Lists, Stacks & Queues Implementations", "order_index": 2, "prereq": "Asymptotic Notations (Big-O, Omega, Theta) & Master Theorem"},
                ]
            },
            {
                "unit": "Unit 2: Trees & Heaps",
                "topics": [
                    {"name": "Binary Search Trees, AVL Trees & Red-Black Tree Balancing", "order_index": 3, "prereq": "Arrays, Linked Lists, Stacks & Queues Implementations"},
                    {"name": "Binary Heaps, Priority Queues & HeapSort Algorithm", "order_index": 4, "prereq": "Binary Search Trees, AVL Trees & Red-Black Tree Balancing"},
                ]
            },
            {
                "unit": "Unit 3: Graphs & Dynamic Programming",
                "topics": [
                    {"name": "Graph Representation, BFS, DFS & Topological Sort", "order_index": 5, "prereq": "Binary Heaps, Priority Queues & HeapSort Algorithm"},
                    {"name": "Shortest Paths (Dijkstra, Bellman-Ford) & Minimum Spanning Trees", "order_index": 6, "prereq": "Graph Representation, BFS, DFS & Topological Sort"},
                    {"name": "Dynamic Programming: Memoization, Tabulation & Optimal Substructure", "order_index": 7, "prereq": "Shortest Paths (Dijkstra, Bellman-Ford) & Minimum Spanning Trees"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "Asymptotic Notations (Big-O, Omega, Theta) & Master Theorem",
                "text": "What is the time complexity of the recurrence relation T(n) = 2T(n/2) + O(n)?",
                "options": ["O(n log n)", "O(n^2)", "O(n)", "O(log n)"],
                "correct_answer": "O(n log n)",
                "difficulty": "medium"
            },
            {
                "topic_name": "Binary Search Trees, AVL Trees & Red-Black Tree Balancing",
                "text": "What is the maximum height of an AVL tree containing n nodes?",
                "options": ["O(log n)", "O(n)", "O(n log n)", "O(sqrt(n))"],
                "correct_answer": "O(log n)",
                "difficulty": "easy"
            },
            {
                "topic_name": "Graph Representation, BFS, DFS & Topological Sort",
                "text": "Which graph traversal strategy uses a FIFO Queue data structure?",
                "options": ["Breadth-First Search (BFS)", "Depth-First Search (DFS)", "In-order Traversal", "Post-order Traversal"],
                "correct_answer": "Breadth-First Search (BFS)",
                "difficulty": "easy"
            },
            {
                "topic_name": "Shortest Paths (Dijkstra, Bellman-Ford) & Minimum Spanning Trees",
                "text": "Why does standard Dijkstra's algorithm fail on graphs with negative edge weights?",
                "options": ["Greedy vertex finalization assumes paths cannot shorten once visited", "It cannot operate on directed edges", "It causes infinite recursion immediately", "Priority queues do not support negative keys"],
                "correct_answer": "Greedy vertex finalization assumes paths cannot shorten once visited",
                "difficulty": "hard"
            },
            {
                "topic_name": "Dynamic Programming: Memoization, Tabulation & Optimal Substructure",
                "text": "What two key properties must a computational problem exhibit for Dynamic Programming to apply?",
                "options": ["Optimal Substructure and Overlapping Subproblems", "Divide-and-conquer and greedy choice", "Randomized state and hash collisions", "Linearity and independence"],
                "correct_answer": "Optimal Substructure and Overlapping Subproblems",
                "difficulty": "medium"
            }
        ]
    },
    {
        "name": "System Design & Distributed Systems",
        "code": "CS-305",
        "description": "Horizontal scaling, microservices design, consensus protocols, cache coherence, and resilient distributed storage.",
        "icon": "🏗️",
        "units": [
            {
                "unit": "Unit 1: Scalability & Networking Primitives",
                "topics": [
                    {"name": "Vertical vs Horizontal Scaling & Load Balancing Techniques", "order_index": 1, "prereq": None},
                    {"name": "Consistent Hashing & Distributed Caching (Redis/Memcached)", "order_index": 2, "prereq": "Vertical vs Horizontal Scaling & Load Balancing Techniques"},
                ]
            },
            {
                "unit": "Unit 2: Storage & Partitioning",
                "topics": [
                    {"name": "Database Sharding, Replication Strategies & Read Replicas", "order_index": 3, "prereq": "Consistent Hashing & Distributed Caching (Redis/Memcached)"},
                    {"name": "CAP Theorem & PACELC Trade-Offs in Distributed Systems", "order_index": 4, "prereq": "Database Sharding, Replication Strategies & Read Replicas"},
                ]
            },
            {
                "unit": "Unit 3: Messaging & Resiliency",
                "topics": [
                    {"name": "Asynchronous Message Queues & Event Streaming (Kafka/RabbitMQ)", "order_index": 5, "prereq": "CAP Theorem & PACELC Trade-Offs in Distributed Systems"},
                    {"name": "Distributed Consensus (Raft, Paxos) & Leader Election", "order_index": 6, "prereq": "Asynchronous Message Queues & Event Streaming (Kafka/RabbitMQ)"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "Vertical vs Horizontal Scaling & Load Balancing Techniques",
                "text": "Which load balancing algorithm distributes requests proportionally based on backend server compute capacity?",
                "options": ["Weighted Round Robin", "Random Selection", "Source IP Hash", "Round Robin"],
                "correct_answer": "Weighted Round Robin",
                "difficulty": "easy"
            },
            {
                "topic_name": "Consistent Hashing & Distributed Caching (Redis/Memcached)",
                "text": "What problem does Consistent Hashing solve when adding or removing cache nodes?",
                "options": ["Minimizes the number of keys that must be remapped across the cluster", "Guarantees zero RAM usage", "Eliminates network latency completely", "Encrypts all stored cache keys"],
                "correct_answer": "Minimizes the number of keys that must be remapped across the cluster",
                "difficulty": "medium"
            },
            {
                "topic_name": "CAP Theorem & PACELC Trade-Offs in Distributed Systems",
                "text": "According to the CAP Theorem, when a network partition occurs in a distributed system, what must the architect choose between?",
                "options": ["Consistency vs Availability", "Cost vs Speed", "Security vs Latency", "Throughput vs Concurrency"],
                "correct_answer": "Consistency vs Availability",
                "difficulty": "easy"
            },
            {
                "topic_name": "Asynchronous Message Queues & Event Streaming (Kafka/RabbitMQ)",
                "text": "What ensures message order within Apache Kafka?",
                "options": ["Messages are strictly ordered within a specific partition", "Kafka sorts messages globally across the entire cluster", "Consumer groups reorder messages randomly", "Zookeeper re-indexes all timestamps"],
                "correct_answer": "Messages are strictly ordered within a specific partition",
                "difficulty": "medium"
            }
        ]
    },
    {
        "name": "Computer Organization & Architecture",
        "code": "CS-201",
        "description": "Processor microarchitecture, instruction set design (RISC/CISC), CPU pipelining hazards, cache memory hierarchy, and I/O bus systems.",
        "icon": "⚙️",
        "units": [
            {
                "unit": "Unit 1: Machine Instructions & ISA",
                "topics": [
                    {"name": "Instruction Set Architecture (ISA) & Addressing Modes", "order_index": 1, "prereq": None},
                    {"name": "Instruction Cycle, Fetch-Decode-Execute & Register Transfers", "order_index": 2, "prereq": "Instruction Set Architecture (ISA) & Addressing Modes"},
                ]
            },
            {
                "unit": "Unit 2: Datapath & Pipelining",
                "topics": [
                    {"name": "ALU Design, Carry-Lookahead Adders & Fast Multipliers", "order_index": 3, "prereq": "Instruction Cycle, Fetch-Decode-Execute & Register Transfers"},
                    {"name": "Instruction Pipelining & Hazards (Structural, Data, Control)", "order_index": 4, "prereq": "ALU Design, Carry-Lookahead Adders & Fast Multipliers"},
                    {"name": "Branch Prediction Strategies & Out-of-Order Execution", "order_index": 5, "prereq": "Instruction Pipelining & Hazards (Structural, Data, Control)"},
                ]
            },
            {
                "unit": "Unit 3: Memory Hierarchy & I/O Systems",
                "topics": [
                    {"name": "Cache Memory Organization (Direct, Set-Associative) & Write Policies", "order_index": 6, "prereq": "Branch Prediction Strategies & Out-of-Order Execution"},
                    {"name": "Virtual Memory Hardware & Translation Lookaside Buffer (TLB)", "order_index": 7, "prereq": "Cache Memory Organization (Direct, Set-Associative) & Write Policies"},
                    {"name": "Direct Memory Access (DMA), Bus Arbitration & Interrupt Controllers", "order_index": 8, "prereq": "Virtual Memory Hardware & Translation Lookaside Buffer (TLB)"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "Instruction Pipelining & Hazards (Structural, Data, Control)",
                "text": "Which pipeline hazard occurs when an instruction depends on the result of a previous instruction that has not yet reached write-back?",
                "options": ["Data Hazard (Read-After-Write)", "Structural Hazard", "Control Hazard", "Branch Hazard"],
                "correct_answer": "Data Hazard (Read-After-Write)",
                "difficulty": "medium"
            },
            {
                "topic_name": "Cache Memory Organization (Direct, Set-Associative) & Write Policies",
                "text": "In a Write-Through cache policy, when a write hit occurs, what is updated?",
                "options": ["Both the cache line and main memory are updated simultaneously", "Only the cache line is updated", "Only main memory is updated", "The block is invalidated immediately"],
                "correct_answer": "Both the cache line and main memory are updated simultaneously",
                "difficulty": "easy"
            }
        ]
    },
    {
        "name": "Theory of Computation & Automata",
        "code": "CS-202",
        "description": "Formal languages, deterministic and non-deterministic finite automata, context-free grammars, Turing machines, and computability theory.",
        "icon": "📐",
        "units": [
            {
                "unit": "Unit 1: Finite Automata & Regular Languages",
                "topics": [
                    {"name": "Deterministic & Non-Deterministic Finite Automata (DFA vs NFA)", "order_index": 1, "prereq": None},
                    {"name": "Regular Expressions, Arden's Theorem & Pumping Lemma for Regular Languages", "order_index": 2, "prereq": "Deterministic & Non-Deterministic Finite Automata (DFA vs NFA)"},
                ]
            },
            {
                "unit": "Unit 2: Context-Free Languages & Pushdown Automata",
                "topics": [
                    {"name": "Context-Free Grammars (CFG), Derivation Trees & Ambiguity", "order_index": 3, "prereq": "Regular Expressions, Arden's Theorem & Pumping Lemma for Regular Languages"},
                    {"name": "Chomsky Normal Form (CNF) & Greibach Normal Form (GNF)", "order_index": 4, "prereq": "Context-Free Grammars (CFG), Derivation Trees & Ambiguity"},
                    {"name": "Pushdown Automata (PDA) & Equivalence with Context-Free Grammars", "order_index": 5, "prereq": "Chomsky Normal Form (CNF) & Greibach Normal Form (GNF)"},
                ]
            },
            {
                "unit": "Unit 3: Turing Machines & Computability",
                "topics": [
                    {"name": "Turing Machines: Formal Definition, Transitions & Universal TM", "order_index": 6, "prereq": "Pushdown Automata (PDA) & Equivalence with Context-Free Grammars"},
                    {"name": "Halting Problem, Rice's Theorem & Decidability vs Undecidability", "order_index": 7, "prereq": "Turing Machines: Formal Definition, Transitions & Universal TM"},
                    {"name": "Computational Complexity: P, NP, NP-Complete and Cook-Levin Theorem", "order_index": 8, "prereq": "Halting Problem, Rice's Theorem & Decidability vs Undecidability"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "Deterministic & Non-Deterministic Finite Automata (DFA vs NFA)",
                "text": "Can every Non-Deterministic Finite Automaton (NFA) be converted into an equivalent Deterministic Finite Automaton (DFA)?",
                "options": ["Yes, using the subset/powerset construction algorithm", "No, NFAs are strictly more powerful than DFAs", "Only if the alphabet contains at most 2 symbols", "Only for finite languages"],
                "correct_answer": "Yes, using the subset/powerset construction algorithm",
                "difficulty": "easy"
            },
            {
                "topic_name": "Halting Problem, Rice's Theorem & Decidability vs Undecidability",
                "text": "Alan Turing proved that the Halting Problem for Turing Machines is:",
                "options": ["Undecidable", "Decidable in polynomial time", "NP-Complete", "Context-free"],
                "correct_answer": "Undecidable",
                "difficulty": "easy"
            }
        ]
    },
    {
        "name": "Compiler Design",
        "code": "CS-306",
        "description": "Lexical tokenization, LL and LR syntax parsing, semantic analysis, intermediate representation generation, and machine code optimization.",
        "icon": "🔬",
        "units": [
            {
                "unit": "Unit 1: Lexical & Syntactic Analysis",
                "topics": [
                    {"name": "Lexical Analysis, Tokenization & Finite State Recognizers (Flex)", "order_index": 1, "prereq": None},
                    {"name": "Top-Down Parsing: Recursive Descent, First & Follow Sets, LL(1) Grammars", "order_index": 2, "prereq": "Lexical Analysis, Tokenization & Finite State Recognizers (Flex)"},
                    {"name": "Bottom-Up Parsing: Shift-Reduce, Operator Precedence & LR/LALR Parsers (Bison)", "order_index": 3, "prereq": "Top-Down Parsing: Recursive Descent, First & Follow Sets, LL(1) Grammars"},
                ]
            },
            {
                "unit": "Unit 2: Semantic Analysis & Intermediate Code",
                "topics": [
                    {"name": "Syntax-Directed Translation (SDT), S-Attributed vs L-Attributed Definitions", "order_index": 4, "prereq": "Bottom-Up Parsing: Shift-Reduce, Operator Precedence & LR/LALR Parsers (Bison)"},
                    {"name": "Symbol Tables, Type Checking & Scope Resolution", "order_index": 5, "prereq": "Syntax-Directed Translation (SDT), S-Attributed vs L-Attributed Definitions"},
                    {"name": "Intermediate Code Representations: Three-Address Code, Quadruples & Triples", "order_index": 6, "prereq": "Symbol Tables, Type Checking & Scope Resolution"},
                ]
            },
            {
                "unit": "Unit 3: Code Optimization & Machine Generation",
                "topics": [
                    {"name": "Basic Blocks, Control Flow Graphs (CFG) & Dominator Trees", "order_index": 7, "prereq": "Intermediate Code Representations: Three-Address Code, Quadruples & Triples"},
                    {"name": "Machine-Independent Code Optimization: Common Subexpressions, Dead Code, Loop Invariants", "order_index": 8, "prereq": "Basic Blocks, Control Flow Graphs (CFG) & Dominator Trees"},
                    {"name": "Register Allocation via Graph Coloring & Target Code Generation", "order_index": 9, "prereq": "Machine-Independent Code Optimization: Common Subexpressions, Dead Code, Loop Invariants"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "Top-Down Parsing: Recursive Descent, First & Follow Sets, LL(1) Grammars",
                "text": "What type of grammar production immediately prevents a grammar from being parsed by a top-down LL(1) parser?",
                "options": ["Left Recursion (A -> Aα)", "Right Recursion (A -> αA)", "Epsilon productions", "Binary operators"],
                "correct_answer": "Left Recursion (A -> Aα)",
                "difficulty": "medium"
            },
            {
                "topic_name": "Register Allocation via Graph Coloring & Target Code Generation",
                "text": "Which graph problem is used to determine whether k registers are sufficient to hold all program variables without spilling?",
                "options": ["k-Colorability of the register interference graph", "Traveling Salesperson", "Shortest Path in Directed Acyclic Graph", "Maximum Bipartite Matching"],
                "correct_answer": "k-Colorability of the register interference graph",
                "difficulty": "hard"
            }
        ]
    },
    {
        "name": "Software Engineering & DevOps",
        "code": "CS-307",
        "description": "Modern software engineering: Agile Scrum, SOLID architecture, design patterns, automated testing, Docker containers, and CI/CD pipelines.",
        "icon": "📦",
        "units": [
            {
                "unit": "Unit 1: SDLC & Agile Engineering",
                "topics": [
                    {"name": "Software Development Life Cycle Models (Waterfall, Spiral, Agile Scrum, Kanban)", "order_index": 1, "prereq": None},
                    {"name": "Requirements Engineering, User Stories & Domain Modeling", "order_index": 2, "prereq": "Software Development Life Cycle Models (Waterfall, Spiral, Agile Scrum, Kanban)"},
                ]
            },
            {
                "unit": "Unit 2: Architecture & Design Patterns",
                "topics": [
                    {"name": "Object-Oriented Design Principles (SOLID) & Clean Architecture", "order_index": 3, "prereq": "Requirements Engineering, User Stories & Domain Modeling"},
                    {"name": "GoF Design Patterns: Creational, Structural & Behavioral (Factory, Singleton, Observer)", "order_index": 4, "prereq": "Object-Oriented Design Principles (SOLID) & Clean Architecture"},
                ]
            },
            {
                "unit": "Unit 3: Testing, Containers & CI/CD",
                "topics": [
                    {"name": "Software Quality Assurance: Unit Testing, Mocking, Integration & TDD", "order_index": 5, "prereq": "GoF Design Patterns: Creational, Structural & Behavioral (Factory, Singleton, Observer)"},
                    {"name": "Containerization with Docker & Multi-Stage Builds", "order_index": 6, "prereq": "Software Quality Assurance: Unit Testing, Mocking, Integration & TDD"},
                    {"name": "Continuous Integration & Continuous Deployment (CI/CD) Pipelines with GitHub Actions", "order_index": 7, "prereq": "Containerization with Docker & Multi-Stage Builds"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "Object-Oriented Design Principles (SOLID) & Clean Architecture",
                "text": "The 'O' in SOLID design principles stands for:",
                "options": ["Open-Closed Principle: Open for extension, closed for modification", "Object-Oriented Principle", "Optimized Pipeline Principle", "Operational Independence"],
                "correct_answer": "Open-Closed Principle: Open for extension, closed for modification",
                "difficulty": "easy"
            },
            {
                "topic_name": "Containerization with Docker & Multi-Stage Builds",
                "text": "Why are Docker multi-stage builds recommended for production images?",
                "options": ["They produce minimal final container images by discarding build tools and intermediate artifacts", "They run tests faster on GPUs", "They allow running multiple operating systems simultaneously", "They eliminate the need for Linux kernels"],
                "correct_answer": "They produce minimal final container images by discarding build tools and intermediate artifacts",
                "difficulty": "medium"
            }
        ]
    },
    {
        "name": "Artificial Intelligence & Machine Learning",
        "code": "CS-401",
        "description": "Heuristic search, supervised learning, regression and classification, support vector machines, deep neural networks, and transformer attention.",
        "icon": "🧠",
        "units": [
            {
                "unit": "Unit 1: Search & Problem Solving",
                "topics": [
                    {"name": "State-Space Representation & Heuristic Search (A* Search, IDA*, Greedy Best-First)", "order_index": 1, "prereq": None},
                    {"name": "Adversarial Game Search, Minimax Algorithm & Alpha-Beta Pruning", "order_index": 2, "prereq": "State-Space Representation & Heuristic Search (A* Search, IDA*, Greedy Best-First)"},
                ]
            },
            {
                "unit": "Unit 2: Classical Machine Learning",
                "topics": [
                    {"name": "Supervised Learning: Linear Regression, Logistic Regression & Gradient Descent", "order_index": 3, "prereq": "Adversarial Game Search, Minimax Algorithm & Alpha-Beta Pruning"},
                    {"name": "Support Vector Machines (SVM), Maximum Margin Hyperplanes & Kernel Trick", "order_index": 4, "prereq": "Supervised Learning: Linear Regression, Logistic Regression & Gradient Descent"},
                    {"name": "Decision Trees, Random Forests & Gradient Boosting (XGBoost)", "order_index": 5, "prereq": "Support Vector Machines (SVM), Maximum Margin Hyperplanes & Kernel Trick"},
                    {"name": "Unsupervised Learning: K-Means Clustering & Principal Component Analysis (PCA)", "order_index": 6, "prereq": "Decision Trees, Random Forests & Gradient Boosting (XGBoost)"},
                ]
            },
            {
                "unit": "Unit 3: Deep Learning & Transformers",
                "topics": [
                    {"name": "Multi-Layer Perceptrons, Activation Functions & Backpropagation Calculus", "order_index": 7, "prereq": "Unsupervised Learning: K-Means Clustering & Principal Component Analysis (PCA)"},
                    {"name": "Convolutional Neural Networks (CNN) for Computer Vision", "order_index": 8, "prereq": "Multi-Layer Perceptrons, Activation Functions & Backpropagation Calculus"},
                    {"name": "Recurrent Models, LSTM, Self-Attention & Transformer Architecture", "order_index": 9, "prereq": "Convolutional Neural Networks (CNN) for Computer Vision"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "State-Space Representation & Heuristic Search (A* Search, IDA*, Greedy Best-First)",
                "text": "Under what condition is the A* graph search algorithm guaranteed to find the optimal path?",
                "options": ["When the heuristic function h(n) is admissible (never overestimates the true cost)", "When all edge weights are identical", "When h(n) = 0 for every state", "When the branching factor is less than 3"],
                "correct_answer": "When the heuristic function h(n) is admissible (never overestimates the true cost)",
                "difficulty": "medium"
            },
            {
                "topic_name": "Support Vector Machines (SVM), Maximum Margin Hyperplanes & Kernel Trick",
                "text": "What is the primary mathematical purpose of the Kernel Trick in Support Vector Machines?",
                "options": ["Implicitly map input data into a higher-dimensional space where it becomes linearly separable", "Accelerate disk reading times", "Compress image pixels", "Generate randomized weight distributions"],
                "correct_answer": "Implicitly map input data into a higher-dimensional space where it becomes linearly separable",
                "difficulty": "medium"
            }
        ]
    },
    {
        "name": "Cyber Security & Cryptography",
        "code": "CS-402",
        "description": "Cryptographic foundations: symmetric block ciphers (AES), public key cryptography (RSA), SHA hashing, PKI certificates, and defensive protocols.",
        "icon": "🛡️",
        "units": [
            {
                "unit": "Unit 1: Security Fundamentals & Symmetric Ciphers",
                "topics": [
                    {"name": "Security Architecture, CIA Triad, Threat Modeling & Kerckhoffs's Principle", "order_index": 1, "prereq": None},
                    {"name": "Classical Ciphers vs Modern Block Ciphers: DES, 3DES & AES Encryption", "order_index": 2, "prereq": "Security Architecture, CIA Triad, Threat Modeling & Kerckhoffs's Principle"},
                    {"name": "Block Cipher Modes of Operation: ECB, CBC, CFB, OFB & GCM Authenticated Encryption", "order_index": 3, "prereq": "Classical Ciphers vs Modern Block Ciphers: DES, 3DES & AES Encryption"},
                ]
            },
            {
                "unit": "Unit 2: Asymmetric Cryptography & Digital Signatures",
                "topics": [
                    {"name": "Number Theoretic Foundations: Modular Arithmetic, Euler's Totient & Fermat's Little Theorem", "order_index": 4, "prereq": "Block Cipher Modes of Operation: ECB, CBC, CFB, OFB & GCM Authenticated Encryption"},
                    {"name": "Public Key Cryptography: Diffie-Hellman Key Exchange & RSA Algorithm", "order_index": 5, "prereq": "Number Theoretic Foundations: Modular Arithmetic, Euler's Totient & Fermat's Little Theorem"},
                    {"name": "Cryptographic Hash Functions (SHA-256), HMAC & Digital Signature Algorithm (DSA)", "order_index": 6, "prereq": "Public Key Cryptography: Diffie-Hellman Key Exchange & RSA Algorithm"},
                ]
            },
            {
                "unit": "Unit 3: Network Security & Vulnerability Analysis",
                "topics": [
                    {"name": "Public Key Infrastructure (PKI), Digital Certificates (X.509) & Certificate Authorities", "order_index": 7, "prereq": "Cryptographic Hash Functions (SHA-256), HMAC & Digital Signature Algorithm (DSA)"},
                    {"name": "Transport Layer Security (TLS 1.3 Handshake) & IPSec Virtual Private Networks", "order_index": 8, "prereq": "Public Key Infrastructure (PKI), Digital Certificates (X.509) & Certificate Authorities"},
                    {"name": "Web Application Vulnerabilities (OWASP Top 10: SQLi, XSS, CSRF) & Zero Trust Defense", "order_index": 9, "prereq": "Transport Layer Security (TLS 1.3 Handshake) & IPSec Virtual Private Networks"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "Public Key Cryptography: Diffie-Hellman Key Exchange & RSA Algorithm",
                "text": "What computational difficulty underpins the security of the standard RSA cryptosystem?",
                "options": ["Difficulty of factoring the product of two large prime numbers", "Computing discrete logarithms in polynomial time", "Solving traveling salesperson in linear time", "Inverting SHA-256 hashes"],
                "correct_answer": "Difficulty of factoring the product of two large prime numbers",
                "difficulty": "medium"
            },
            {
                "topic_name": "Web Application Vulnerabilities (OWASP Top 10: SQLi, XSS, CSRF) & Zero Trust Defense",
                "text": "What is the most effective primary defense against SQL Injection vulnerabilities?",
                "options": ["Parameterized queries / Prepared statements", "Client-side input length limits", "Hashing input strings with MD5", "Restricting database ports to port 80"],
                "correct_answer": "Parameterized queries / Prepared statements",
                "difficulty": "easy"
            }
        ]
    },
    {
        "name": "Cloud Computing & Virtualization",
        "code": "CS-403",
        "description": "Cloud infrastructure architecture, hypervisors and OS containers, serverless computing, object storage, and resilient cloud-native networking.",
        "icon": "☁️",
        "units": [
            {
                "unit": "Unit 1: Cloud Architecture & Service Models",
                "topics": [
                    {"name": "Cloud Computing Principles, NIST Characteristics & Deployment Models (Public, Private, Hybrid)", "order_index": 1, "prereq": None},
                    {"name": "Cloud Service Models: IaaS vs PaaS vs SaaS & Shared Responsibility Model", "order_index": 2, "prereq": "Cloud Computing Principles, NIST Characteristics & Deployment Models (Public, Private, Hybrid)"},
                ]
            },
            {
                "unit": "Unit 2: Virtualization & Infrastructure Primitives",
                "topics": [
                    {"name": "Hardware Virtualization: Type-1 (Bare Metal) vs Type-2 Hypervisors", "order_index": 3, "prereq": "Cloud Service Models: IaaS vs PaaS vs SaaS & Shared Responsibility Model"},
                    {"name": "Container Virtualization: Linux Cgroups, Namespaces & OCI Container Engines", "order_index": 4, "prereq": "Hardware Virtualization: Type-1 (Bare Metal) vs Type-2 Hypervisors"},
                    {"name": "Distributed Cloud Storage: Block Storage (EBS), File Storage (EFS) & Object Stores (S3)", "order_index": 5, "prereq": "Container Virtualization: Linux Cgroups, Namespaces & OCI Container Engines"},
                ]
            },
            {
                "unit": "Unit 3: Cloud Native & Distributed Resilience",
                "topics": [
                    {"name": "Virtual Private Cloud (VPC), Subnets, Route Tables, NAT Gateways & Security Groups", "order_index": 6, "prereq": "Distributed Cloud Storage: Block Storage (EBS), File Storage (EFS) & Object Stores (S3)"},
                    {"name": "Serverless Computing, Function-as-a-Service (FaaS) & Event-Driven Microservices", "order_index": 7, "prereq": "Virtual Private Cloud (VPC), Subnets, Route Tables, NAT Gateways & Security Groups"},
                    {"name": "Cloud High Availability: Multi-AZ Architectures, Auto-Scaling Groups & Chaos Engineering", "order_index": 8, "prereq": "Serverless Computing, Function-as-a-Service (FaaS) & Event-Driven Microservices"},
                ]
            }
        ],
        "questions": [
            {
                "topic_name": "Hardware Virtualization: Type-1 (Bare Metal) vs Type-2 Hypervisors",
                "text": "What defines a Type-1 (bare-metal) hypervisor compared to a Type-2 hypervisor?",
                "options": ["Type-1 runs directly on the underlying physical hardware without a host OS", "Type-1 requires Windows or macOS to run as an application", "Type-1 does not support network connections", "Type-1 is only implemented in JavaScript"],
                "correct_answer": "Type-1 runs directly on the underlying physical hardware without a host OS",
                "difficulty": "easy"
            },
            {
                "topic_name": "Serverless Computing, Function-as-a-Service (FaaS) & Event-Driven Microservices",
                "text": "What is the primary billing paradigm of Serverless Function-as-a-Service (e.g. AWS Lambda)?",
                "options": ["Pay only for exact compute duration (execution time and memory allocated) when requests trigger the code", "Flat hourly fee regardless of traffic", "Per-terabyte disk lease only", "Monthly server license"],
                "correct_answer": "Pay only for exact compute duration (execution time and memory allocated) when requests trigger the code",
                "difficulty": "easy"
            }
        ]
    }
]

def seed_curriculum():
    db = SessionLocal()
    print("=== SEEDING MULTI-SUBJECT B.TECH CS CURRICULUM ===")
    try:
        for subj_data in SUBJECTS_DATA:
            subject_name = subj_data["name"]
            subject = db.query(Subject).filter(Subject.name == subject_name).first()
            if not subject:
                subject = Subject(
                    name=subject_name,
                    description=subj_data["description"]
                )
                db.add(subject)
                db.commit()
                db.refresh(subject)
                print(f"[CREATED] Subject: {subject.name} (ID: {subject.id})")
            else:
                subject.description = subj_data["description"]
                db.commit()
                print(f"[FOUND] Existing Subject: {subject.name} (ID: {subject.id})")

            # Insert Topics
            topic_lookup = {}
            for unit in subj_data["units"]:
                unit_title = unit["unit"]
                for t in unit["topics"]:
                    t_name = t["name"]
                    topic = db.query(Topic).filter(Topic.subject_id == subject.id, Topic.name == t_name).first()
                    if not topic:
                        topic = Topic(
                            subject_id=subject.id,
                            name=t_name,
                            unit=unit_title,
                            order_index=t["order_index"]
                        )
                        db.add(topic)
                        db.commit()
                        db.refresh(topic)
                        print(f"  + Added Topic: {topic.name} (ID: {topic.id})")
                    else:
                        topic.unit = unit_title
                        topic.order_index = t["order_index"]
                        db.commit()
                    topic_lookup[t_name] = topic

            # Link Prerequisites
            for unit in subj_data["units"]:
                for t in unit["topics"]:
                    if t["prereq"] and t["prereq"] in topic_lookup:
                        curr_topic = topic_lookup[t["name"]]
                        prereq_topic = topic_lookup[t["prereq"]]
                        curr_topic.prerequisite_topic_id = prereq_topic.id
                        db.commit()

            # Seed Questions
            for q_data in subj_data.get("questions", []):
                t_obj = topic_lookup.get(q_data["topic_name"])
                if not t_obj:
                    continue
                existing_q = db.query(Question).filter(
                    Question.topic_id == t_obj.id,
                    Question.text == q_data["text"]
                ).first()
                if not existing_q:
                    q = Question(
                        topic_id=t_obj.id,
                        text=q_data["text"],
                        options=q_data["options"],
                        correct_answer=q_data["correct_answer"],
                        difficulty=q_data["difficulty"],
                        is_verified=True
                    )
                    db.add(q)
                    db.commit()
                    print(f"    * Seeded MCQ for [{t_obj.name}]: {q.text[:40]}...")

        print("\n[SUCCESS] Curriculum seeded with 5 core B.Tech subjects, complete topic DAGs, and question banks!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_curriculum()
