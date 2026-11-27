"""
AxonAI Comprehensive Academic Course Ingestor
Generates authoritative university-level notes for the 5 core CS subjects and embeds them into Pinecone.
"""
import os
import sys
import hashlib
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.retrieval import retrieval_service
from app.core.config import settings

COURSE_MATERIALS = {
    "cs301_operating_systems_comprehensive.txt": {
        "subject": "Operating Systems",
        "citation": "Silberschatz, Galvin & Gagne - Operating System Concepts (10th Ed)",
        "content": """# CS-301: OPERATING SYSTEMS - UNIVERSITY LECTURE & SYSTEMS MECHANICS
Reference: Operating System Concepts (Silberschatz, Galvin & Gagne, 10th Ed)

## UNIT 1: SYSTEM ARCHITECTURE, DUAL-MODE HARDWARE, AND SYSTEM CALLS
The Operating System operates as a resource allocator and hardware abstraction layer.
Modern microprocessors enforce dual-mode operation via CPU control bits:
1. User Mode (Ring 3, Mode Bit = 1): Execution of user applications. Direct execution of privileged instructions (e.g., modifying control registers CR0/CR3, direct physical memory addressing, disabling hardware interrupts) causes an immediate general protection fault (GPF).
2. Kernel Mode / Supervisor Mode (Ring 0, Mode Bit = 0): Unrestricted execution environment reserved exclusively for the OS kernel core, device drivers, and core interrupt handlers.

### System Call Mechanics & Software Traps
When a user space thread executes an I/O request (such as read() or fork()):
1. The user application populates CPU registers with the syscall index number (e.g., RAX on x86-64) and arguments (RDI, RSI, RDX).
2. The user code executes a software interrupt or specialized trap instruction: `syscall` / `sysenter` (or legacy `int 0x80`).
3. Hardware transitions the CPU Mode Bit from 1 to 0 (Kernel Mode), switches the stack pointer from User Stack (RSP) to Kernel Interrupt Stack, and jumps to the Interrupt Descriptor Table (IDT) handler registered at boot time.
4. The OS syscall dispatcher validates pointers and permissions, executes the requested driver service, and places the return code into RAX.
5. The kernel executes `sysret` / `sysexit`, flipping the CPU Mode Bit back to 1 and restoring the user-space Instruction Pointer (RIP).

## UNIT 2: PROCESS LIFECYCLE, CONTEXT SWITCHING & CPU SCHEDULING
A Process is a program in active execution consisting of:
- Virtual address space layout: Text segment (code), Data segment (initialized globals), BSS (uninitialized globals), Heap (dynamic runtime allocations via brk/sbrk/mmap growing upward), and Stack (local frames, return addresses growing downward).
- Process Control Block (PCB / Linux `task_struct`): Contains PID, Process State, Program Counter, CPU registers state, priority score, MMU page table root pointer (CR3), and file descriptor table array.

### Process States & Transitions
1. New: Process is being instantiated.
2. Ready: Resides in the scheduler ready queue awaiting CPU allocation.
3. Running: CPU instructions are currently being dispatched.
4. Waiting / Blocked: Relinquished CPU awaiting I/O or semaphore event.
5. Terminated: Execution finished; remains a Zombie until parent consumes exit status via waitpid().

### Context Switching Overhead
A Context Switch involves saving the current CPU registers into the outgoing process PCB, flushing or switching the MMU Page Directory Base Register (CR3), invalidating non-global TLB entries, and reloading the incoming process registers. This takes 1-5 microseconds of direct CPU latency plus indirect cache-miss penalties.

### CPU Scheduling Algorithms
1. First-Come, First-Served (FCFS): Non-preemptive FIFO queue. Suffer from Convoy Effect (short tasks trapped behind massive CPU-bound tasks).
2. Shortest Job First (SJF / SRTF): Provably optimal minimum average waiting time. Impossible to know future burst lengths precisely; estimated via Exponential Moving Average: $\tau_{n+1} = \alpha t_n + (1 - \alpha)\tau_n$. Preemptive variant is Shortest Remaining Time First.
3. Round Robin (RR): Preemptive scheduling with a defined Time Quantum (typically 10-100 ms). If quantum is infinite, degrades to FCFS. If quantum is infinitesimal, context switch overhead dominates throughput.
4. Multi-Level Feedback Queue (MLFQ): Multiple priority queues with differing time quanta. CPU-bound jobs drop to lower priority queues with longer quanta; I/O-bound interactive jobs remain at top priority queues.

## UNIT 3: CONCURRENCY, SYNCHRONIZATION & DEADLOCKS
Race conditions occur when multiple concurrent threads read and write shared memory locations with outcome dependent on arbitrary execution interleaving.

### Critical Section Problem Criteria
1. Mutual Exclusion: If thread T1 is executing in its critical section, no other thread may enter.
2. Progress: If no thread is in the critical section and some wish to enter, only those not in their remainder section participate in the decision, and selection cannot be postponed indefinitely.
3. Bounded Waiting: A bound must exist on the number of times other threads can enter after a thread has requested entry, preventing starvation.

### Hardware Synchronization Primitives
Atomic Instructions: `TestAndSet(&lock)` and `CompareAndSwap(&val, expected, new_val)` execute atomically on the memory bus using the hardware `LOCK` prefix, eliminating software race windows.

### Semaphores and Mutexes
- Counting Semaphore: Integer value `S` with atomic operations `wait()` (P) which decrements and blocks if $S \le 0$, and `signal()` (V) which increments and unblocks waiting threads.
- Binary Semaphore (Mutex): Integer value 0 or 1. Strict mutual exclusion.

### Deadlock Analysis & Banker's Algorithm
Four simultaneous Coffman conditions are required for deadlock:
1. Mutual Exclusion (non-shareable resource).
2. Hold and Wait (holding allocated resources while requesting additional ones).
3. No Preemption (resources cannot be forcibly reclaimed).
4. Circular Wait (closed loop chain of processes waiting for resources).

Banker's Algorithm maintains safety state checking:
For process $i$, with Need matrix $Need[i][j] = Max[i][j] - Allocation[i][j]$.
A state is Safe if there exists a safe sequence $<P_1, P_2, \dots, P_n>$ such that for each $P_i$, the resources $Need_i \le Available + \sum_{k=1}^{i-1} Allocation_k$.

## UNIT 4: MEMORY MANAGEMENT, PAGING, AND VIRTUAL MEMORY
Virtual Memory decouples the logical address space seen by user programs from physical RAM addresses, allowing processes larger than physical RAM to execute and providing per-process memory isolation.

### Paging Architecture & Multi-Level Page Tables
- Virtual Address format: Page Number ($p$) and Page Offset ($d$).
- For 4 KB pages ($2^{12}$ bytes), the lowest 12 bits represent the page offset $d$.
- Page Table Entry (PTE): Maps Virtual Page Number (VPN) to Physical Frame Number (PFN). Contains flags: Present/Valid bit, Read/Write bit, User/Supervisor bit, Accessed bit, and Dirty bit.
- Multi-Level Paging: On 64-bit x86-64 (4-level paging: PML4 -> PDP -> PD -> PT -> Physical Frame), avoids allocating millions of unused intermediate page tables by keeping page directory trees sparse.

### Translation Lookaside Buffer (TLB) & Effective Memory Access Time (EMAT)
The TLB is high-speed associative hardware cache (CAM) on the CPU die storing recent VPN -> PFN translations:
- TLB Hit: Translation resolved in 0.5 to 1 CPU clock cycle.
- TLB Miss: Hardware page table walker traverses DRAM page tables (multiple memory accesses), inserts entry into TLB, evicting an older entry.
- EMAT Calculation: $EMAT = HitRate \times (t_{TLB} + t_{RAM}) + (1 - HitRate) \times (t_{TLB} + (Levels + 1) \times t_{RAM})$.

### Demand Paging & Page Fault Handling
Demand paging loads pages into RAM only when referenced:
1. CPU references virtual memory address whose PTE Valid Bit is 0.
2. Hardware generates Page Fault Exception (Vector 14). CPU saves state and traps to OS kernel.
3. OS inspects virtual memory area (VMA). If invalid access, delivers SIGSEGV. If valid, locates page on swap disk.
4. OS finds free physical frame in RAM (or executes page replacement algorithm if RAM is full).
5. Issues asynchronous disk I/O to read page into chosen frame. Process is placed into Waiting state.
6. Upon disk completion interrupt, OS updates PTE with frame number, sets Valid Bit = 1, and marks Dirty = 0.
7. OS reschedules process, restarting the exact trapped instruction.

### Page Replacement Algorithms
- FIFO: First-in, First-out. Suffer from Belady's Anomaly (allocating more physical page frames can paradoxically increase the page fault count).
- Optimal (OPT / MIN): Evict page that will not be referenced for the longest future duration. Provably minimal faults; used as theoretical benchmark.
- Least Recently Used (LRU): Approximates Optimal by evicting page unreferenced for the longest past duration. Stack algorithm immune to Belady's Anomaly.
- Clock Algorithm (Second Chance): Uses single reference bit per page. Circular pointer scans frames: if bit is 1, clears to 0 and advances; if bit is 0, chooses frame for eviction.

## UNIT 5: FILE SYSTEMS, INODES & STORAGE
The Virtual File System (VFS) abstracts diverse file systems (ext4, NTFS, XFS) through uniform POSIX syscalls: open, read, write, close.

### Unix Inode Architecture
An Inode (Index Node) stores all metadata for a file except its name and directory entry:
- File owner UID, Group GID, Mode permissions (rwxrwxrwx).
- File size in bytes, timestamps (atime, mtime, ctime), link count.
- Direct block pointers (e.g., 12 direct pointers pointing directly to disk data blocks).
- Single indirect pointer (points to block of pointers), Double indirect pointer, and Triple indirect pointer, allowing files to scale into terabytes with fast small-file lookups.
- Hard Links: Multiple directory entries pointing to the same Inode number.
- Soft Links (Symlinks): Independent file whose data block stores the pathname string of target.
"""
    },
    "cs302_dbms_comprehensive.txt": {
        "subject": "Database Management Systems",
        "citation": "Silberschatz, Korth & Sudarshan - Database System Concepts (7th Ed)",
        "content": """# CS-302: DATABASE MANAGEMENT SYSTEMS - ADVANCED THEORY & ENGINE INTERNALS
Reference: Database System Concepts (Silberschatz, Korth, Sudarshan, 7th Ed)

## UNIT 1: RELATIONAL DATA MODEL & FORMAL RELATIONAL ALGEBRA
The Relational Model represents data as relations (tables), where each row is a tuple and each column is an attribute over a defined domain.
A Relation Schema $R(A_1, A_2, \dots, A_n)$ defines relation structure.

### Fundamental Relational Algebra Operations
1. Selection ($\sigma_{predicate}(R)$): Filters tuples satisfying propositional logic predicate.
2. Projection ($\pi_{A_1, \dots, A_k}(R)$): Retains specified attribute columns and eliminates duplicate tuples.
3. Cartesian Product ($R \times S$): Combines every tuple in $R$ with every tuple in $S$.
4. Set Union ($R \cup S$), Set Difference ($R - S$), Set Intersection ($R \cap S$): Require union compatibility (same arity and compatible domains).
5. Natural Join ($R \bowtie S$): Performs Cartesian product, enforces equality on common attribute names, and projects away duplicate columns.
6. Theta Join ($R \bowtie_{\theta} S$): Conditional Cartesian product where condition $\theta$ is satisfied.

### Integrity Constraints
- Entity Integrity: Primary key attributes cannot contain NULL values.
- Referential Integrity: Foreign key value in child relation must match an existing primary key in parent relation or be completely NULL.

## UNIT 2: RELATIONAL DATABASE DESIGN & NORMALIZATION THEORY
Normalization decomposes relations to eliminate update anomalies, insertion anomalies, and deletion anomalies while maintaining lossless-join and dependency preservation.

### Functional Dependencies & Armstrong's Axioms
A functional dependency $\alpha \to \beta$ holds on $R$ if whenever two tuples agree on $\alpha$, they must agree on $\beta$.
Armstrong's Axioms (Sound and Complete):
1. Reflexivity: If $\beta \subseteq \alpha$, then $\alpha \to \beta$.
2. Augmentation: If $\alpha \to \beta$, then $\gamma\alpha \to \gamma\beta$.
3. Transitivity: If $\alpha \to \beta$ and $\beta \to \gamma$, then $\alpha \to \gamma$.
Derived Rules: Union, Decomposition, Pseudotransitivity.
Attribute Closure $\alpha^+$: Set of all attributes functionally determined by $\alpha$ under closure $F^+$.

### Normal Forms Hierarchy
1. First Normal Form (1NF): All attribute domains contain only atomic, indivisible values (no multi-valued sets or composite nested records).
2. Second Normal Form (2NF): Relation is in 1NF and no non-prime attribute is partially dependent on any candidate key (every non-prime attribute is fully functionally dependent on whole candidate key).
3. Third Normal Form (3NF): Relation is in 2NF and for every non-trivial functional dependency $\alpha \to \beta$:
   - $\alpha$ is a superkey of $R$, OR
   - Each attribute in $\beta - \alpha$ is a prime attribute (part of some candidate key).
   Eliminates transitive dependencies. Always guarantees lossless-join and dependency preservation.
4. Boyce-Codd Normal Form (BCNF): For every non-trivial functional dependency $\alpha \to \beta$, $\alpha$ MUST be a superkey of $R$.
   Strictly stronger than 3NF. Eliminates all redundancy based on functional dependencies, but cannot always preserve all functional dependencies upon decomposition.

## UNIT 3: STORAGE ENGINE, B+ TREES & INDEXING MECHANICS
Database engines organize tables into 4 KB or 8 KB disk blocks (pages) containing slotted page architecture (header with tuple offsets, data growing backward from page bottom).

### B+ Tree Index Architecture
A B+ Tree is a self-balancing, multi-way search tree of order $M$:
- All data records or record pointers reside exclusively in Leaf Nodes.
- Internal Nodes store search keys and child page pointers strictly to guide navigation.
- Leaf nodes are linked sequentially via bidirectional sibling pointers (doubly linked list), enabling $O(\log_M N)$ point queries and blazingly fast $O(K)$ sequential range scans.
- Balanced Height: Every leaf node resides at the exact same depth.
- Node Fill Factor: Each internal node has at least $\lceil M / 2 \rceil$ child pointers and at most $M$ pointers.

### Clustered vs Non-Clustered Indexes
- Clustered Index (Primary Index): Determines the physical disk sorting order of the table rows. A table can have at most one clustered index. Leaves contain actual data row bytes.
- Non-Clustered Index (Secondary Index): Independent B+ Tree structure whose leaf nodes contain index keys and row pointers (RID or primary key values) pointing back to the clustered base table.

### Hash Indexing
Hash tables offer $O(1)$ point lookups using bucket directories, but are completely incapable of range queries (`WHERE age BETWEEN 20 AND 30`).

## UNIT 4: TRANSACTION PROCESSING & ACID PROPERTIES
A Transaction is a logical unit of database work executed as a series of read and write operations.
The ACID Guarantees:
1. Atomicity: All operations in transaction succeed, or none occur (all or nothing rollback).
2. Consistency: Execution preserves all declared database integrity constraints and business invariants.
3. Isolation: Concurrent execution produces the exact same state as if transactions executed serially without interference.
4. Durability: Once a transaction commits, its modifications are permanently recorded on non-volatile storage, surviving power failures and OS crashes.

### Transaction Isolation Levels (ANSI SQL Standard)
1. Read Uncommitted: Permits Dirty Reads (reading uncommitted changes from concurrent transactions).
2. Read Committed: Guarantees reading only committed data. Prevents dirty reads; allows Non-Repeatable Reads.
3. Repeatable Read: Guarantees re-reading a row yields the same values. Prevents non-repeatable reads; allows Phantom Reads (new rows inserted by concurrent transactions).
4. Serializable: Absolute isolation. Prevents dirty reads, non-repeatable reads, and phantom reads through 2PL or serializable snapshot isolation.

### Serializability & Precedence Graphs
A concurrent schedule $S$ is Conflict Serializable if it is conflict equivalent to some serial schedule.
Two operations conflict if they belong to different transactions, access the same data item, and at least one is a Write.
Precedence Graph (Serialization Graph): Directed graph where nodes are transactions. A directed edge $T_i \to T_j$ exists if $T_i$ executes an operation that conflicts with a subsequent operation in $T_j$.
Theorem: A schedule $S$ is conflict serializable IF AND ONLY IF its precedence graph contains NO directed cycles.

## UNIT 5: CONCURRENCY CONTROL & CRASH RECOVERY
### Two-Phase Locking (2PL)
Enforces conflict serializability through lock acquisition and release phases:
1. Growing Phase: Transaction acquires locks (Shared 'S' or Exclusive 'X'). No locks may be released.
2. Shrinking Phase: Transaction releases locks. No new locks may be acquired.
- Strict 2PL: Transaction holds all Exclusive locks until commit/abort time, preventing cascading aborts.
- Rigorous 2PL: Transaction holds ALL Shared and Exclusive locks until commit/abort time.

### Deadlock Resolution in DBMS
- Deadlock Detection: Wait-For Graph (WFG). Cycle indicates deadlock; database engine selects and aborts a victim transaction.
- Deadlock Prevention: Timestamps based on transaction start time:
  - Wait-Die (Non-preemptive): Older transaction waits for younger; younger transaction requesting resource from older transaction immediately aborts and dies.
  - Wound-Wait (Preemptive): Older transaction immediately wounds (preempts and aborts) younger transaction; younger transaction waits for older.

### Write-Ahead Logging (WAL) & ARIES Recovery
WAL Invariant: Log records describing a page change MUST be flushed to non-volatile disk before the modified data page itself is written to disk.
ARIES Recovery Phases after Crash:
1. Analysis Phase: Scans log forward from last checkpoint to identify active transactions (loser set) and dirty pages in buffer pool.
2. Redo Phase: Replays all logged changes forward from the oldest unwritten page LSN to restore the exact state prior to crash ("repeat history").
3. Undo Phase: Scans backward from crash point, rolling back all operations of uncommitted transactions in the loser set, writing compensation log records (CLRs).
"""
    },
    "cs303_computer_networks_comprehensive.txt": {
        "subject": "Computer Networks",
        "citation": "Kurose & Ross - Computer Networking: A Top-Down Approach (8th Ed)",
        "content": """# CS-303: COMPUTER NETWORKS - PROTOCOL ARCHITECTURE & SYSTEMS ENGINEERING
Reference: Computer Networking: A Top-Down Approach (Kurose & Ross, 8th Ed)

## UNIT 1: NETWORK ARCHITECTURE, OSI 7-LAYER & TCP/IP MODELS
Modern computer networks are organized into layered protocol stacks, isolating responsibilities through standard interfaces.

### OSI 7-Layer Reference Model vs TCP/IP Suite
1. Physical Layer: Transmission of raw, unstructured bitstreams over physical mediums (copper wire, fiber optics, wireless RF). Defines voltages, baud rates, pinouts.
2. Data Link Layer (Frames): Node-to-node hop delivery over shared mediums. MAC addressing (48-bit EUI-48), framing, error detection via Cyclic Redundancy Check (CRC-32), and media access control (CSMA/CD on Ethernet, CSMA/CA on Wi-Fi).
3. Network Layer (Packets): Host-to-host logical routing across heterogeneous networks. Logical IPv4/IPv6 addressing, routing algorithms, packet fragmentation, and ICMP diagnostics.
4. Transport Layer (Segments): Process-to-process communication multiplexing via 16-bit Port Numbers. Connection management, reliability, flow control, and congestion control (TCP vs UDP).
5. Application Layer (Messages): End-user network applications and semantics: HTTP, DNS, SMTP, SSH, WebSockets.

### Encapsulation and Protocol Data Units (PDUs)
Data is encapsulated downward: Application Data -> Transport Segment (TCP/UDP header) -> Network Packet (IP header) -> Data Link Frame (MAC header + CRC trailer) -> Physical Bits.

## UNIT 2: DATA LINK LAYER & ERROR DETECTION MECHANICS
- Framing: Delimits frame boundaries using byte stuffing or bit stuffing (inserting 0 after five consecutive 1s).
- Error Detection via Cyclic Redundancy Check (CRC): Divides data bit sequence by a generator polynomial $G$ using modulo-2 binary arithmetic. The remainder $R$ is appended as the frame check sequence (FCS). Receiver verifies remainder upon dividing received frame by $G$ is zero.

### Flow Control on Link Layer
- Stop-and-Wait: Sender transmits one frame and waits for ACK before sending next. Severe channel underutilization on long delay-bandwidth links.
- Go-Back-N (Sliding Window): Sender can transmit up to $N$ unacknowledged frames. Uses cumulative ACKs. If a frame is lost, receiver discards out-of-order frames, forcing sender to retransmit all unacknowledged frames from lost sequence number onward.
- Selective Repeat: Receiver buffers out-of-order frames in receiver window and sends individual ACKs. Sender retransmits only the exact lost frames upon timer expiration. Requires window size $W \le 2^{k-1}$ for $k$-bit sequence numbers to prevent ambiguous frame wrapping.

## UNIT 3: NETWORK LAYER, IP ADDRESSING & ROUTING ALGORITHMS
IPv4 uses 32-bit addresses formatted as dotted decimal; IPv6 uses 128-bit hexadecimal addresses.

### Subnetting & Classless Inter-Domain Routing (CIDR)
CIDR replaces legacy Class A/B/C networks with prefix notation $a.b.c.d/n$, where $n$ is network prefix bits and $32 - n$ is host bits.
Subnet Mask: Bitwise AND of IP address and Subnet Mask yields the Subnet Network ID.
Example: $192.168.1.0/24$ provides $2^{32-24} = 256$ total addresses, with $254$ usable host addresses (all 0s is network ID, all 1s is local broadcast).

### Dynamic Routing Protocols & Algorithms
1. Link-State Routing (Dijkstra's Algorithm): Every router floods network with link-state advertisements (LSAs), building complete global network topology graph. Routers compute shortest path tree from source to all destinations. Used in OSPF (Open Shortest Path First). Complexity $O(|E| + |V|\log|V|)$.
2. Distance-Vector Routing (Bellman-Ford Algorithm): Distributed asynchronous algorithm. Routers maintain distance vectors containing cost to all known destinations and periodically share tables only with direct immediate neighbors: $D_x(y) = \min_v \{ c(x,v) + D_v(y) \}$. Suffer from Count-to-Infinity Problem; mitigated via Split Horizon and Poisoned Reverse. Used in RIP.
3. Border Gateway Protocol (BGP-4): Path-vector protocol powering the global Internet inter-domain routing between Autonomous Systems (AS). Enforces political and economic routing policies.

## UNIT 4: TRANSPORT LAYER, TCP MECHANICS & CONGESTION CONTROL
The Transport Layer multiplexes host communication using 16-bit Port numbers (Well-known ports 0-1023, Ephemeral ports 49152-65535).
- UDP (User Datagram Protocol): Connectionless, lightweight, unreliable, no flow control or congestion control. Low latency header (8 bytes). Ideal for VoIP, DNS, and real-time gaming.
- TCP (Transmission Control Protocol): Connection-oriented, byte-stream, reliable, full-duplex delivery with flow control and congestion control. Header size 20-60 bytes.

### TCP Three-Way Handshake Connection Establishment
1. SYN: Client sends segment with `SYN=1`, random Initial Sequence Number $ISN_C$, and options (MSS, Window Scale). State: SYN_SENT.
2. SYN-ACK: Server allocates transmission buffers, responds with `SYN=1, ACK=1`, $AckNum = ISN_C + 1$, and its own $ISN_S$. State: SYN_RCVD.
3. ACK: Client responds with `ACK=1`, $AckNum = ISN_S + 1$, and may include initial application payload. Connection transitions to ESTABLISHED on both peers.

### TCP Four-Way Teardown (Graceful Close)
1. Active closer sends segment with `FIN=1`. Transitions to FIN_WAIT_1.
2. Passive receiver responds with `ACK=1`. Transitions to CLOSE_WAIT; client enters FIN_WAIT_2.
3. Passive receiver finishes sending remaining data and transmits its own `FIN=1`. Transitions to LAST_ACK.
4. Active closer sends `ACK=1` and enters TIME_WAIT state for $2 \times MSL$ (Maximum Segment Lifetime, typically 60-120 seconds) to ensure delayed duplicate packets die off and final ACK was received.

### Flow Control vs Congestion Control
- Flow Control: Protects the receiving host buffer from being overwhelmed. Receiver advertises available buffer space in the `Receive Window (rwnd)` header field. Sender enforces $FlightBytes \le rwnd$.
- Congestion Control: Protects intermediate network routers from buffer bloat and queue drop. Sender maintains `Congestion Window (cwnd)`. Effective transmission window is $\min(cwnd, rwnd)$.

### Modern TCP Congestion Control Algorithms (AIMD & Reno)
1. Slow Start: Initial $cwnd = 10 \times MSS$. For every ACK received, $cwnd$ increases by 1 MSS (exponential growth per RTT: $1 \to 2 \to 4 \to 8 \dots$) until reaching Slow Start Threshold ($ssthresh$).
2. Congestion Avoidance (Additive Increase): Once $cwnd \ge ssthresh$, $cwnd$ increases linearly by $1 \times MSS$ per complete RTT window.
3. Congestion Detection:
   - Triple Duplicate ACKs: Fast Retransmit triggers immediately without waiting for retransmission timer. Fast Recovery sets $ssthresh = cwnd / 2$ and reduces $cwnd$ to $ssthresh + 3$ (Multiplicative Decrease).
   - Retransmission Timeout (RTO): Drastic event indicating severe network queue collapse. $ssthresh$ cut to $cwnd / 2$, $cwnd$ reset to $1 \times MSS$, restarting Slow Start.

## UNIT 5: APPLICATION LAYER PROTOCOLS & SECURITY
- Domain Name System (DNS): Hierarchical distributed database mapping hostnames to IP addresses. Root servers -> Top-Level Domain (TLD) servers -> Authoritative servers. Uses UDP port 53 for standard queries, TCP port 53 for zone transfers.
- HTTP/1.1 vs HTTP/2 vs HTTP/3:
  - HTTP/1.1: Persistent TCP connections, but suffers from Head-of-Line (HoL) blocking at application level.
  - HTTP/2: Binary framing layer, multiplexed concurrent streams over single TCP connection, HPACK header compression. Suffer from TCP-level HoL blocking on packet drops.
  - HTTP/3: Operates over QUIC (Quick UDP Internet Connections), eliminating TCP head-of-line blocking and integrating TLS 1.3 encryption directly into transport handshake.
"""
    },
    "cs304_dsa_comprehensive.txt": {
        "subject": "Data Structures & Algorithms",
        "citation": "Cormen, Leiserson, Rivest & Stein - Introduction to Algorithms (CLRS, 4th Ed)",
        "content": """# CS-304: DATA STRUCTURES & ALGORITHMS - RIGOROUS ASYMPTOTICS & SYSTEM COMPLEXITY
Reference: Introduction to Algorithms (Cormen, Leiserson, Rivest, Stein, 4th Ed)

## UNIT 1: ASYMPTOTIC NOTATION, RECURRENCES & AMORTIZATION
Asymptotic notation characterizes algorithm efficiency independently of specific hardware or compilers.
1. Big-O Notation ($O(g(n))$): Upper Bound. $f(n) \in O(g(n))$ if $\exists c > 0, n_0 > 0$ such that $0 \le f(n) \le c \cdot g(n)$ for all $n \ge n_0$.
2. Big-Omega ($\Omega(g(n))$): Lower Bound. $f(n) \in \Omega(g(n))$ if $\exists c > 0, n_0 > 0$ such that $0 \le c \cdot g(n) \le f(n)$ for all $n \ge n_0$.
3. Big-Theta ($\Theta(g(n))$): Asymptotically Tight Bound. Holds if $f(n) \in O(g(n))$ and $f(n) \in \Omega(g(n))$.

### Master Theorem for Divide-and-Conquer Recurrences
For recurrence relations of the form $T(n) = aT(n/b) + f(n)$ where $a \ge 1, b > 1$:
Let critical exponent be $c_{crit} = \log_b a$.
1. Case 1: If $f(n) = O(n^{c_{crit} - \epsilon})$ for some $\epsilon > 0$, then $T(n) = \Theta(n^{\log_b a})$.
2. Case 2: If $f(n) = \Theta(n^{c_{crit}} \log^k n)$ for $k \ge 0$, then $T(n) = \Theta(n^{\log_b a} \log^{k+1} n)$.
3. Case 3: If $f(n) = \Omega(n^{c_{crit} + \epsilon})$ for $\epsilon > 0$, and regularity condition $a f(n/b) \le c f(n)$ holds for $c < 1$, then $T(n) = \Theta(f(n))$.

### Amortized Analysis Techniques
Calculates the average running time per operation over a worst-case sequence of operations:
- Aggregate Method: Show sequence of $n$ operations takes total time $T(n)$; amortized cost is $T(n) / n$.
- Accounting (Banker's) Method: Assign artificial credits to cheap operations to pay for expensive future operations (e.g., dynamic array capacity doubling has amortized $O(1)$ push).
- Potential Method: Defines potential function $\Phi(D)$ mapping data structure state to real number. Amortized cost $\hat{c}_i = c_i + \Phi(D_i) - \Phi(D_{i-1})$.

## UNIT 2: ADVANCED TREE STRUCTURES & BALANCING MECHANICS
### Binary Search Tree (BST) Invariant
For every node $X$: all keys in left subtree are strictly less than $X.key$, and all keys in right subtree are strictly greater than $X.key$. Inorder traversal visits keys in ascending sorted order. Worst case degrades to $O(n)$ linear chain on pre-sorted inputs.

### AVL Trees (Strict Height Balance)
- Balance Factor $BF(node) = Height(LeftSubtree) - Height(RightSubtree) \in \{-1, 0, +1\}$.
- If $|BF| > 1$, self-balancing rotations restore height balance in $O(1)$ time:
  1. Left-Left (LL) Heavy: Single Right Rotation.
  2. Right-Right (RR) Heavy: Single Left Rotation.
  3. Left-Right (LR) Heavy: Double Rotation (Left rotate child, Right rotate parent).
  4. Right-Left (RL) Heavy: Double Rotation (Right rotate child, Left rotate parent).
- Maximum height $h < 1.44 \log_2(n + 2)$. Search, insert, and delete are strictly $O(\log n)$.

### Red-Black Trees (Relaxed Color Invariants)
A self-balancing BST where each node is colored Red or Black:
1. Every node is either Red or Black. The root is always Black.
2. Every leaf (NIL pointer) is Black.
3. If a node is Red, both of its children MUST be Black (no consecutive red nodes).
4. For each node, all simple paths from the node to descendant leaves contain the exact same number of Black nodes (Black-Height invariant).
- Maximum height $h \le 2 \log_2(n + 1)$. Widely adopted in standard libraries (C++ `std::map`, Java `TreeMap`, Linux Completely Fair Scheduler) due to fewer rotations on insert/delete than AVL.

## UNIT 3: GRAPH ALGORITHMS & TOPOLOGICAL SORTING
Graphs $G = (V, E)$ represented via Adjacency Matrix ($O(|V|^2)$ memory, $O(1)$ edge lookup) or Adjacency List ($O(|V| + |E|)$ memory, optimal for sparse real-world graphs).

### Graph Traversals
- Breadth-First Search (BFS): Uses FIFO queue. Discovers shortest path in terms of hop count on unweighted graphs. Time $O(|V| + |E|)$.
- Depth-First Search (DFS): Uses recursion/LIFO stack. Labels edges as Tree, Back, Forward, or Cross edges. A directed graph has a cycle IF AND ONLY IF DFS encounters a Back edge. Time $O(|V| + |E|)$.

### Topological Sort & Kahn's Algorithm
Topological sorting of a Directed Acyclic Graph (DAG) is a linear ordering of vertices such that for every directed edge $(u, v)$, vertex $u$ comes before $v$.
Kahn's Algorithm (In-degree Queue Method):
1. Compute in-degree (number of incoming edges) for every vertex in $G$.
2. Enqueue all vertices with in-degree 0 into a FIFO queue.
3. While queue is not empty:
   - Dequeue vertex $u$ and append to topological order list.
   - For each neighbor $v$ of $u$: decrement in-degree of $v$ by 1.
   - If in-degree of $v$ becomes 0, enqueue $v$.
4. If output order length $< |V|$, the graph contains at least one cycle (cannot be topologically sorted). Complexity $O(|V| + |E|)$.

### Shortest Path Algorithms
1. Dijkstra's Algorithm: Greedy single-source shortest path on graphs with non-negative edge weights. Maintains min-priority queue of tentative distances. Time $O((|V| + |E|)\log|V|)$.
2. Bellman-Ford Algorithm: Handles negative edge weights. Relaxes all $|E|$ edges $|V| - 1$ times. Can detect negative weight cycles. Time $O(|V| \cdot |E|)$.
3. Floyd-Warshall Algorithm: Dynamic programming all-pairs shortest path: $D^{(k)}[i][j] = \min(D^{(k-1)}[i][j], D^{(k-1)}[i][k] + D^{(k-1)}[k][j])$. Time $O(|V|^3)$.

## UNIT 4: DYNAMIC PROGRAMMING PRINCIPLES & FORMULATION
Dynamic Programming solves optimization problems by breaking them into overlapping subproblems and memoizing results to eliminate redundant computation.

### Two Key Ingredients of Dynamic Programming
1. Optimal Substructure: An optimal solution to the overall problem contains within it optimal solutions to subproblems.
2. Overlapping Subproblems: A recursive algorithm revisits the same subproblems repeatedly rather than generating new subproblems.

### Classic Formulations
1. 0/1 Knapsack Problem:
   - State: $DP[i][w]$ represents maximum value achievable using a subset of items $1 \dots i$ with maximum weight capacity $w$.
   - Recurrence: If $weight[i] > w$: $DP[i][w] = DP[i-1][w]$.
     Else: $DP[i][w] = \max(DP[i-1][w], DP[i-1][w - weight[i]] + value[i])$.
   - Complexity: $O(N \cdot W)$ pseudo-polynomial time, space optimizable to $O(W)$ using 1D array traversed backward.
2. Longest Common Subsequence (LCS):
   - State: $DP[i][j]$ is length of LCS between string $X[1 \dots i]$ and $Y[1 \dots j]$.
   - Recurrence: If $X[i] == Y[j]$: $DP[i][j] = DP[i-1][j-1] + 1$.
     Else: $DP[i][j] = \max(DP[i-1][j], DP[i][j-1])$.
   - Time & Space: $O(M \cdot N)$.
"""
    },
    "cs305_system_design_comprehensive.txt": {
        "subject": "System Design & Distributed Systems",
        "citation": "Martin Kleppmann - Designing Data-Intensive Applications (O'Reilly)",
        "content": """# CS-305: SYSTEM DESIGN & DISTRIBUTED SYSTEMS - HIGH-SCALE ARCHITECTURE
Reference: Designing Data-Intensive Applications (Martin Kleppmann)

## UNIT 1: SCALABILITY, PERFORMANCE METRICS & RELIABILITY
High-scale software systems are evaluated on three primary dimensions:
1. Reliability: Continuing to work correctly even in the face of hardware faults, software bugs, or human error.
2. Scalability: The system's ability to maintain performance as load (requests per second, data volume) increases.
3. Maintainability: Enabling engineering teams to easily operate, comprehend, and adapt system components over time.

### Latency vs Throughput
- Throughput: Number of operations or requests completed per second (RPS / QPS).
- Latency: Time taken for a single request to be processed and returned.
- Percentile Metrics (p50, p95, p99, p99.9): High-percentile latency ("tail latency") represents the slowest experiences which disproportionately impact high-value user sessions.

### Vertical vs Horizontal Scaling
- Vertical Scaling (Scale Up): Adding more CPU cores, RAM, and NVMe SSDs to a single physical machine. Hard physical limits, high costs, and single point of failure (SPOF).
- Horizontal Scaling (Scale Out): Distributing computational workloads and data across dozens or thousands of commodity server nodes behind load balancers. Requires distributed coordination.

## UNIT 2: LOAD BALANCING & CONSISTENT HASHING MECHANICS
Load balancers distribute incoming network traffic across upstream server clusters to prevent hotspots and provide high availability.

### Load Balancing Algorithms
1. Round Robin / Weighted Round Robin: Sequentially distributes requests across nodes based on assigned capacity weights.
2. Least Connections / Least Response Time: Directs new connections to the server currently processing the fewest active connections or with lowest latency.
3. IP Hash: Hashes client source IP to deterministically bind a client session to the same upstream server.

### Consistent Hashing & Ring Topology
Traditional modular hashing $node = hash(key) \pmod N$ fails when adding or removing nodes, causing nearly $100\%$ of keys to remap and evicting caches worldwide.
Consistent Hashing maps both servers and cache keys to the same circular 32-bit or 64-bit integer hash ring ($0 \dots 2^{32}-1$):
- Each key is assigned to the first server node encountered moving clockwise around the ring.
- When a node is added or removed, only $K/N$ keys need to be remapped on average.
- Virtual Nodes (V-Nodes): Each physical machine is mapped to multiple pseudo-random positions on the ring (e.g., 100-250 vnodes per server). This solves the Hotspot problem and distributes data with high uniformity across servers with differing hardware capacities.

## UNIT 3: DATA PARTITIONING (SHARDING), REPLICATION & CACHING
### Database Sharding
Sharding breaks large monolithic datasets into smaller, distinct subsets stored on independent database instances:
1. Range-Based Sharding: Partitions data based on key ranges (e.g., A-E, F-J). Supports range queries, but causes severe write hotspots on monotonically increasing keys (e.g., timestamps).
2. Hash-Based Sharding: Partitions data based on $hash(key)$. Distributes write loads evenly, but makes range scans require querying every shard ("scatter-gather").

### Replication Topologies
- Single-Leader (Master-Slave): All writes directed exclusively to leader. Leader streams replication log (WAL) to read replicas. Read replicas handle read-heavy traffic.
- Multi-Leader: Multiple nodes accept writes. Useful across multi-datacenter deployments; requires conflict resolution mechanisms (Last-Write-Wins, CRDTs).
- Leaderless (Dynamo-style): Client writes directly to multiple replicas. Quorum condition: $W + R > N$ guarantees that the read quorum overlaps with the write quorum by at least one node containing the latest update.

### Caching Strategies & Eviction Policies
Caches store frequently accessed data in fast in-memory structures (Redis, Memcached):
1. Cache-Aside (Lazy Loading): Application queries cache. On cache miss, reads from database, populates cache, and returns result.
2. Write-Through: Application writes to cache; cache immediately and synchronously writes to database before confirming success.
3. Write-Behind (Write-Back): Application writes to cache; cache acknowledges immediately and batches writes asynchronously to database (high throughput, risk of data loss on crash).
4. Eviction Policies: Least Recently Used (LRU - doubly linked list + hash map), Least Frequently Used (LFU), Time-To-Live (TTL).

## UNIT 4: THE CAP THEOREM, PACELC & DISTRIBUTED CONSENSUS
### The CAP Theorem (Brewer's Conjecture)
In an asynchronous distributed data store subject to network partitions, you can guarantee at most two of the following three properties:
1. Consistency (Linearizability): Every read receives the most recent write or an error.
2. Availability: Every non-failing node returns a non-error response for every request, without guarantee that it contains the latest write.
3. Partition Tolerance: The system continues to operate despite arbitrary packet loss or network partitions between nodes.
Since physical networks inevitably experience latency and disconnections, Partition Tolerance ($P$) is mandatory. Systems must trade off between $CP$ (Consistency over Availability) and $AP$ (Availability over Consistency).

### The PACELC Theorem
Expands CAP to normal operating conditions without network partitions:
If there is a Partition ($P$), trade off Availability ($A$) and Consistency ($C$);
ELSE ($E$), trade off Latency ($L$) and Consistency ($C$).

### Distributed Consensus & The Raft Algorithm
Consensus ensures multiple distributed servers agree on a sequence of state machine operations even when some fail:
Raft decomposes consensus into three independent subproblems:
1. Leader Election: When an existing leader heartbeat times out, a node transitions to Candidate, increments term number, votes for itself, and requests votes. Becomes Leader upon receiving majority votes ($N/2 + 1$).
2. Log Replication: Leader appends client commands to its log and sends `AppendEntries` RPCs to followers. Commits entries once replicated on majority.
3. Safety: If a leader has committed a log entry for a given term, that entry will be present in the logs of the leaders for all higher terms.
"""
    }
}

def run_ingestion():
    print("=" * 70)
    print("  AXONAI CURRICULUM RAG KNOWLEDGE BASE INGESTION ENGINE")
    print(f"  Target Pinecone Index: {settings.PINECONE_INDEX_NAME} (1536-dim)")
    print(f"  Embedding Provider:    {settings.EMBEDDING_PROVIDER} ({settings.EMBEDDING_MODEL})")
    print("=" * 70)

    pdf_dir = Path(__file__).resolve().parent.parent.parent / "data" / "pdfs"
    pdf_dir.mkdir(parents=True, exist_ok=True)

    # 1. Write the rich, deep academic notes into data/pdfs/
    for filename, info in COURSE_MATERIALS.items():
        file_path = pdf_dir / filename
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(info["content"].strip())
        print(f"[Generated] {filename} ({round(file_path.stat().st_size / 1024, 1)} KB)")

    # 2. Chunk and embed into Pinecone
    total_vectors = 0
    for filename, info in COURSE_MATERIALS.items():
        subject_name = info["subject"]
        citation_label = info["citation"]
        content = info["content"]

        # Simple semantic paragraph/section chunker
        paragraphs = content.split("\n\n")
        chunks = []
        current_chunk = ""

        for p in paragraphs:
            p = p.strip()
            if not p:
                continue
            if len(current_chunk) + len(p) < 1200:
                current_chunk += "\n\n" + p
            else:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                current_chunk = p

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        print(f"\nProcessing '{filename}' for [{subject_name}]: {len(chunks)} semantic chunks")

        # Process embeddings in batches of 5 to avoid API rate limits
        vectors = []
        batch_size = 5
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            try:
                embeddings = retrieval_service.embeddings.embed_documents(batch)
                for idx, (chunk, emb) in enumerate(zip(batch, embeddings)):
                    chunk_id = hashlib.sha256(f"{filename}:{i + idx}".encode()).hexdigest()[:18]
                    vectors.append({
                        "id": f"academic_{chunk_id}",
                        "values": emb,
                        "metadata": {
                            "subject": subject_name,
                            "source_type": "textbook_curriculum",
                            "source_url_or_filename": citation_label,
                            "text": chunk
                        }
                    })
            except Exception as e:
                print(f"  [Warning] Batch embedding failed at {i}: {e}")

        if vectors:
            retrieval_service.index.upsert(vectors=vectors)
            print(f"  -> Successfully upserted {len(vectors)} vectors into Pinecone for {subject_name}!")
            total_vectors += len(vectors)

    print("\n" + "=" * 70)
    print(f" INGESTION COMPLETE: {total_vectors} high-density vectors upserted into Pinecone!")
    print("=" * 70)

    # 3. Check live index stats
    try:
        stats = retrieval_service.get_index_stats()
        print(f"Updated Pinecone Index Stats: {stats}")
    except Exception as e:
        print(f"Could not retrieve updated stats: {e}")

if __name__ == "__main__":
    run_ingestion()
