// ============================================================================
// AxonAI University Curriculum Study Notes Repository
// Complete Academic Disciplines: OS, DBMS, Networks, DSA, System Design
// ============================================================================

export const CURATED_TOPIC_NOTES = {
  // ==========================================================================
  // DISCIPLINE 1: OPERATING SYSTEMS
  // ==========================================================================
  "OS Architecture & Dual Mode Operations": {
    subject: "Operating Systems",
    title: "Operating System Architecture & Dual Mode Execution",
    readTime: "8 min read",
    prerequisites: ["Computer Organization Basics", "CPU Registers"],
    overview: "The Operating System operates as a resource arbitrator and extended machine. To prevent rogue or malfunctioning software from corrupting system memory or halting the CPU, hardware enforces dual-mode execution: privileged Kernel Mode (Ring 0) and unprivileged User Mode (Ring 3).",
    keyConcepts: [
      {
        heading: "Monolithic vs Microkernel Architectures",
        body: "• Monolithic Kernels (Linux, FreeBSD): Core services (VFS, process scheduler, IPC, device drivers) execute inside privileged supervisor space. Provides peak throughput with zero context-switch penalty between subsystems, but an unhandled driver fault crashes the entire kernel.\n• Microkernels (QNX, seL4): Only minimal scheduling, memory paging, and IPC run in Ring 0. Device drivers, file systems, and network stacks run as isolated user-space daemons, maximizing fault isolation at the expense of IPC overhead."
      },
      {
        heading: "Hardware Mode Bit & Transitions",
        body: "• The CPU Program Status Word (PSW) contains a hardware Mode Bit (0 = Kernel Mode, 1 = User Mode).\n• When an application invokes a system call or a hardware interrupt fires, the CPU hardware atomically transitions the Mode Bit from 1 to 0 and jumps to a predefined vector in the Interrupt Descriptor Table (IDT).\n• The return instruction (IRET / SYSRET) resets the Mode Bit to 1 and returns control to user space."
      },
      {
        heading: "Privileged Instructions",
        body: "Privileged instructions can only execute in Ring 0: modifying page table base registers (CR3 in x86), clearing hardware interrupts (CLI), halting the CPU (HLT), and executing raw port I/O (IN/OUT). Executing these in User Mode triggers a General Protection Fault (SIGSEGV)."
      }
    ],
    codeExample: {
      lang: "c",
      title: "POSIX Syscall Invocation via Inline Assembly (x86_64)",
      code: `// Direct Linux syscall trap without libc wrapper
#include <unistd.h>

long sys_write(int fd, const void *buf, size_t count) {
    long ret;
    __asm__ volatile (
        "mov $1, %%rax\\n\\t"     // Syscall number 1 = sys_write
        "mov %1, %%rdi\\n\\t"     // arg1: file descriptor
        "mov %2, %%rsi\\n\\t"     // arg2: buffer pointer
        "mov %3, %%rdx\\n\\t"     // arg3: count
        "syscall\\n\\t"           // Hardware trap to Ring 0
        "mov %%rax, %0\\n\\t"     // Return value in RAX
        : "=r"(ret)
        : "r"((long)fd), "r"(buf), "r"(count)
        : "rax", "rdi", "rsi", "rdx", "rcx", "r11", "memory"
    );
    return ret;
}`
    },
    takeaways: [
      "Hardware timers (Programmable Interval Timers) guarantee that the kernel always regains CPU control, preventing infinite loops in user space.",
      "Dual mode protection protects page tables and hardware registers from user-mode tampering.",
      "Context switches between user space and kernel space incur register save/restore and TLB invalidation overhead."
    ],
    externalLinks: [
      { label: "OSTEP: CPU Virtualization & Direct Execution", url: "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf" },
      { label: "NPTEL: Operating Systems Core Architecture", url: "https://nptel.ac.in/courses/106106144" }
    ]
  },

  "System Calls, Traps and Interrupt Handling": {
    subject: "Operating Systems",
    title: "System Calls, Traps, Faults, and Interrupt Handling",
    readTime: "9 min read",
    prerequisites: ["OS Architecture & Dual Mode Operations"],
    overview: "An interrupt is an asynchronous or synchronous event that diverts the CPU from current instruction flow to execute an Interrupt Service Routine (ISR). Traps are software-generated synchronous interrupts used for system calls, while hardware interrupts handle device signaling.",
    keyConcepts: [
      {
        heading: "Classification of Control Transfers",
        body: "• Hardware Interrupt (Asynchronous): Triggered by external hardware (keyboard, disk controller, network card, timer). Not correlated with current instruction.\n• Trap / Software Interrupt (Synchronous): Intentionally invoked by program instructions (e.g. syscall, int 0x80) to request kernel services.\n• Exception / Fault (Synchronous): Unintentional hardware error generated during instruction execution (Page Fault, Division by Zero, Invalid Opcode)."
      },
      {
        heading: "Interrupt Handling Lifecycle",
        body: "1. Device signals interrupt line on APIC (Advanced Programmable Interrupt Controller).\n2. CPU completes current instruction execution and checks interrupt flag (IF).\n3. Hardware pushes PSW, CS, and RIP/EIP to the kernel stack.\n4. Hardware switches to Ring 0 and indexes the Interrupt Descriptor Table (IDT).\n5. Top-half handler executes in atomic context (acknowledges device, schedules bottom half).\n6. Bottom-half / Tasklet executes deferred, non-critical processing with interrupts enabled."
      }
    ],
    codeExample: {
      lang: "c",
      title: "Linux Kernel Top-Half / Bottom-Half Interrupt Handler Pattern",
      code: `// Linux kernel module ISR design pattern
#include <linux/interrupt.h>
#include <linux/workqueue.h>

static struct work_struct deferred_work;

// Bottom-half work handler (interrupts enabled, can sleep/allocate)
static void bottom_half_worker(struct work_struct *work) {
    pr_info("AxonAI: Processing packet queue in bottom-half context\\n");
}

// Top-half ISR (fast, atomic, interrupts disabled)
static irqreturn_t device_isr_handler(int irq, void *dev_id) {
    // 1. Acknowledge hardware interrupt register
    // 2. Schedule bottom-half deferred work
    schedule_work(&deferred_work);
    return IRQ_HANDLED;
}`
    },
    takeaways: [
      "Top-half ISRs must execute in minimal time with interrupts disabled to prevent dropped hardware signals.",
      "Bottom-half mechanisms (Softirqs, Tasklets, Workqueues) allow intensive I/O data processing without freezing the CPU.",
      "Page Faults are repairable exceptions where the OS loads missing disk pages into RAM before restarting the faulting instruction."
    ],
    externalLinks: [
      { label: "Linux Kernel Documentation: Interrupts and IRQ Handling", url: "https://www.kernel.org/doc/html/latest/core-api/genericirq.html" },
      { label: "GeeksforGeeks: System Calls in Operating System", url: "https://www.geeksforgeeks.org/system-calls-in-operating-system/" }
    ]
  },

  "Process Control Block & Context Switching": {
    subject: "Operating Systems",
    title: "Process Control Block (PCB), Process States & Context Switching",
    readTime: "10 min read",
    prerequisites: ["System Calls, Traps and Interrupt Handling"],
    overview: "A Process is an active program in execution with private virtual address space and kernel execution context. The Process Control Block (PCB) is the primary kernel data structure maintaining the entire state of an executing task.",
    keyConcepts: [
      {
        heading: "Process Anatomy in Memory",
        body: "• Text Segment: Executable machine instructions (read-only, shared across instances).\n• Data Segment: Initialized global and static variables.\n• BSS Segment: Uninitialized global/static data (zero-initialized by kernel loader).\n• Heap: Dynamically allocated memory (malloc/new, grows upward toward high addresses).\n• Stack: Stack frames for active function calls, local variables, return addresses (grows downward)."
      },
      {
        heading: "5-State Process Transition Model",
        body: "• New: Process initialized, awaiting kernel memory allocation.\n• Ready: Residing in memory, queued in runqueue awaiting CPU scheduler assignment.\n• Running: Actively executing instructions on a CPU core.\n• Waiting / Blocked: Awaiting external I/O completion, page fault resolution, or mutex lock acquisition.\n• Terminated / Zombie: Execution finished; PCB retained until parent harvests return status via waitpid()."
      },
      {
        heading: "Context Switch Mechanics & Cost",
        body: "When switching from Process P1 to P2:\n1. Save CPU registers (RAX, RBX, RCX, RDX, RSP, RBP, RIP, RFLAGS) into P1's PCB.\n2. Update scheduler state (P1 -> READY or WAITING; P2 -> RUNNING).\n3. Switch Memory Mapping: Load P2's Page Table Base into CR3 register.\n4. Flush TLB entries (or use PCID tags) to prevent stale virtual address resolution.\n5. Restore P2's CPU registers from P2's PCB and jump to P2's saved instruction pointer."
      }
    ],
    codeExample: {
      lang: "c",
      title: "POSIX Process Forking, Exit Status & Zombie Prevention",
      code: `#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>

int main() {
    pid_t pid = fork();
    if (pid < 0) {
        perror("Fork failed");
        exit(EXIT_FAILURE);
    }
    if (pid == 0) {
        // Child execution path
        printf("[Child] PID: %d, executing task...\\n", getpid());
        exit(42); // Exit with return code 42
    } else {
        // Parent execution path
        int status;
        waitpid(pid, &status, 0); // Reaps child, preventing zombie state
        if (WIFEXITED(status)) {
            printf("[Parent] Child %d reaped successfully with exit code: %d\\n", pid, WEXITSTATUS(status));
        }
    }
    return 0;
}`
    },
    takeaways: [
      "Zombie process: Process terminated execution but parent has not invoked wait(). Retains PID in process table.",
      "Orphan process: Parent died before child; re-parented to init (PID 1) or systemd, which automatically reaps it.",
      "Direct Context Switch cost: Register save/restore (1-2 microseconds); Indirect cost: TLB invalidation and CPU cache cold misses (tens of microseconds)."
    ],
    externalLinks: [
      { label: "Linux Kernel task_struct Definition", url: "https://elixir.bootlin.com/linux/latest/source/include/linux/sched.h" },
      { label: "OSTEP: Process Abstraction", url: "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-api.pdf" }
    ]
  },

  "CPU Scheduling Algorithms (FCFS, SJF, RR, Priority)": {
    subject: "Operating Systems",
    title: "CPU Scheduling Algorithms: FCFS, SJF, Round Robin & Multi-Level Feedback",
    readTime: "11 min read",
    prerequisites: ["Process Control Block & Context Switching"],
    overview: "CPU scheduling selects an executable process from the ready queue when the CPU becomes idle. Schedulers optimize for CPU utilization, throughput, turnaround time, waiting time, and response time.",
    keyConcepts: [
      {
        heading: "Core Metrics & Definitions",
        body: "• Turnaround Time: Completion Time - Arrival Time\n• Waiting Time: Turnaround Time - Burst Time\n• Response Time: Time from arrival until first CPU dispatch\n• Convoy Effect: Short processes stalled behind a long, CPU-bound process (hallmark of FCFS)."
      },
      {
        heading: "Comparison of Classical Scheduling Algorithms",
        body: "• FCFS (First-Come, First-Served): Non-preemptive, FIFO queue. Susceptible to convoy effect; poor average waiting time.\n• SJF / SRTF (Shortest Job First): Provably minimal average waiting time. Requires future burst prediction (exponential smoothing: τ_n+1 = α*t_n + (1-α)*τ_n). Risk of starvation for long processes.\n• Round Robin (RR): Preemptive using fixed time quantum (q). Fair and responsive for interactive systems. If q is too small, context switch overhead dominates; if q is too large, degrades to FCFS.\n• Priority Scheduling: Processes scheduled by priority value. Solves starvation via aging (incrementally boosting priority of waiting tasks)."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Round Robin Scheduling Algorithm with Accurate Quantum Expiry",
      code: `def round_robin_scheduler(processes, quantum):
    """
    processes: list of dicts [{'pid': 1, 'arrival': 0, 'burst': 8}, ...]
    Returns: timeline and average waiting time
    """
    queue = []
    time = 0
    remaining = {p['pid']: p['burst'] for p in processes}
    arrived = sorted(processes, key=lambda x: x['arrival'])
    idx = 0
    waiting_times = {}

    while idx < len(arrived) and arrived[idx]['arrival'] <= time:
        queue.append(arrived[idx]['pid'])
        idx += 1

    while queue:
        curr = queue.pop(0)
        p_obj = next(p for p in processes if p['pid'] == curr)
        exec_time = min(remaining[curr], quantum)
        remaining[curr] -= exec_time
        time += exec_time

        # Check for newly arrived processes during execution window
        while idx < len(arrived) and arrived[idx]['arrival'] <= time:
            queue.append(arrived[idx]['pid'])
            idx += 1

        if remaining[curr] > 0:
            queue.append(curr)
        else:
            # Process completed
            turnaround = time - p_obj['arrival']
            waiting_times[curr] = turnaround - p_obj['burst']

    avg_wait = sum(waiting_times.values()) / len(processes)
    return avg_wait, waiting_times`
    },
    takeaways: [
      "Rule of Thumb: Quantum should be selected such that 80% of CPU bursts are shorter than the time quantum.",
      "Linux Completely Fair Scheduler (CFS) replaces rigid queues with a Red-Black Tree ordered by virtual runtime (vruntime).",
      "Priority Inversion: Low-priority task holding a mutex blocks high-priority task. Solved via Priority Inheritance Protocol."
    ],
    externalLinks: [
      { label: "OSTEP: CPU Scheduling Principles", url: "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-sched.pdf" },
      { label: "Linux CFS Scheduler Internals", url: "https://docs.kernel.org/scheduler/sched-design-CFS.html" }
    ]
  },

  "Inter-Process Communication & Synchronization (Semaphores, Mutex)": {
    subject: "Operating Systems",
    title: "IPC, Critical Section, Mutexes, Semaphores & Deadlock Avoidance",
    readTime: "12 min read",
    prerequisites: ["Process Control Block & Context Switching"],
    overview: "Concurrent processes executing in shared address spaces or collaborating across systems require robust synchronization primitives to prevent race conditions and ensure data consistency in critical sections.",
    keyConcepts: [
      {
        heading: "Critical Section Problem Requirements",
        body: "1. Mutual Exclusion: If Process P is executing in its critical section, no other processes can be in theirs.\n2. Progress: If no process is in its critical section and some wish to enter, selection cannot be postponed indefinitely.\n3. Bounded Waiting: A bound must exist on the number of times other processes enter their critical section after a process has requested entry."
      },
      {
        heading: "Mutex vs Counting Semaphore",
        body: "• Mutex (Mutual Exclusion Lock): Binary lock with ownership semantics. Only the thread that locked the mutex is permitted to unlock it. Supports priority inheritance to prevent priority inversion.\n• Semaphore: Integer counter initialized to resource count N. wait() (P operation) decrements counter and blocks if counter < 0; signal() (V operation) increments counter and unblocks waiting task. Has no ownership semantics (can be signaled by any thread, ideal for producer-consumer signaling)."
      }
    ],
    codeExample: {
      lang: "c",
      title: "POSIX Producer-Consumer Solution using Semaphores & Mutex",
      code: `#include <pthread.h>
#include <semaphore.h>
#include <stdio.h>

#define BUFFER_SIZE 5
int buffer[BUFFER_SIZE];
int in = 0, out = 0;

sem_t empty_slots; // Initialized to BUFFER_SIZE
sem_t full_slots;  // Initialized to 0
pthread_mutex_t mutex;

void* producer(void* arg) {
    int item = 101;
    sem_wait(&empty_slots);            // Decrement empty count
    pthread_mutex_lock(&mutex);       // Enter critical section
    buffer[in] = item;
    in = (in + 1) % BUFFER_SIZE;
    pthread_mutex_unlock(&mutex);     // Exit critical section
    sem_post(&full_slots);             // Signal new item available
    return NULL;
}

void* consumer(void* arg) {
    sem_wait(&full_slots);             // Wait for available item
    pthread_mutex_lock(&mutex);       // Enter critical section
    int item = buffer[out];
    out = (out + 1) % BUFFER_SIZE;
    pthread_mutex_unlock(&mutex);     // Exit critical section
    sem_post(&empty_slots);            // Signal free slot
    return NULL;
}`
    },
    takeaways: [
      "Hardware Atomic Primitives: Test-And-Set (TAS) and Compare-And-Swap (CAS) underpin modern lock-free data structures.",
      "Spinlocks vs Sleep Locks: Spinlocks burn CPU cycles while spinning and are ideal for short waits in kernel ISRs; sleep locks put threads to sleep via futex.",
      "Deadlock risk: Never acquire multiple locks in differing orders across threads. Always enforce a strict global lock hierarchy."
    ],
    externalLinks: [
      { label: "OSTEP: Semaphores & Concurrency", url: "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-sema.pdf" },
      { label: "Linux Futex (Fast Userspace Mutex) Specification", url: "https://man7.org/linux/man-pages/man2/futex.2.html" }
    ]
  },

  "Deadlock Characterization, Prevention & Banker's Algorithm": {
    subject: "Operating Systems",
    title: "Deadlock Characterization, Coffman Conditions & Banker's Algorithm",
    readTime: "11 min read",
    prerequisites: ["Inter-Process Communication & Synchronization (Semaphores, Mutex)"],
    overview: "A Deadlock is an unrecoverable state where a set of processes are permanently blocked because each process is holding a resource and waiting for another resource held by another process in the same set.",
    keyConcepts: [
      {
        heading: "Coffman Conditions (All 4 Must Hold Simultaneously)",
        body: "1. Mutual Exclusion: At least one resource must be held in a non-shareable mode.\n2. Hold and Wait: A process must hold at least one resource and wait to acquire additional resources held by other processes.\n3. No Preemption: Resources cannot be forcibly seized; can only be released voluntarily after task completion.\n4. Circular Wait: A closed chain of processes P0, P1, ..., Pn exists such that P0 waits for P1, P1 waits for P2, and Pn waits for P0."
      },
      {
        heading: "Banker's Algorithm Safety Invariant",
        body: "• Developed by Edsger Dijkstra for resource allocation in multiprogrammed operating systems.\n• Key Matrices: Available[m], Max[n][m], Allocation[n][m], Need[n][m] = Max[n][m] - Allocation[n][m].\n• Safety Test: Simulates if system can grant requests without leaving the safe zone. Finds a safe sequence <P1, P2, ..., Pn> where each process can satisfy its Max Need with currently available resources plus resources freed by previously finished processes."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Banker's Algorithm Safety State Verification in Python",
      code: `def is_safe_state(available, allocation, need):
    """
    Verifies if resource allocation state satisfies Banker's Safety Criteria.
    """
    n_processes = len(allocation)
    n_resources = len(available)
    work = list(available)
    finish = [False] * n_processes
    safe_sequence = []

    while len(safe_sequence) < n_processes:
        found = False
        for p in range(n_processes):
            if not finish[p]:
                # Check if Need <= Work for all resource types
                if all(need[p][r] <= work[r] for r in range(n_resources)):
                    # Reclaim allocated resources upon simulated completion
                    for r in range(n_resources):
                        work[r] += allocation[p][r]
                    finish[p] = True
                    safe_sequence.append(p)
                    found = True
                    break
        if not found:
            return False, [] # Deadlock / Unsafe state detected

    return True, safe_sequence`
    },
    takeaways: [
      "Deadlock Prevention: Eliminate at least one Coffman condition (e.g. enforce total global lock acquisition ordering to eliminate Circular Wait).",
      "Deadlock Avoidance (Banker's): Dynamically inspects resource request graphs to ensure the system never enters an unsafe state.",
      "Deadlock Detection & Recovery: Run cycle detection (Tarjan's algorithm) on Resource Allocation Graph; terminate lowest priority process or roll back to checkpoint."
    ],
    externalLinks: [
      { label: "GeeksforGeeks: Banker's Algorithm", url: "https://www.geeksforgeeks.org/bankers-algorithm-in-operating-system-2/" },
      { label: "OSTEP: Deadlock Conditions and Prevention", url: "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-deadlocks.pdf" }
    ]
  },

  "Virtual Memory, Paging, Segmentation and TLB": {
    subject: "Operating Systems",
    title: "Virtual Memory, Multi-Level Page Tables & Translation Lookaside Buffer (TLB)",
    readTime: "12 min read",
    prerequisites: ["OS Architecture & Dual Mode Operations"],
    overview: "Virtual Memory gives each application an illusion of a contiguous, private memory space, decoupling programmer logical address space from physical DRAM layout while providing memory protection and demand paging.",
    keyConcepts: [
      {
        heading: "Paging Architecture & Address Translation",
        body: "• Virtual Address is partitioned into: Page Number (VPN) and Page Offset.\n• Hardware MMU translates VPN to Physical Frame Number (PFN) via the Page Table.\n• Page Table Entry (PTE) contains: PFN, Valid/Present bit, Read/Write bit, User/Supervisor bit, Dirty bit, and Accessed bit."
      },
      {
        heading: "Translation Lookaside Buffer (TLB) & Multi-Level Tables",
        body: "• Without TLB: Every memory lookup requires two physical RAM accesses (one for PTE, one for target byte).\n• TLB: High-speed hardware associative cache holding recently translated VPN -> PFN mappings.\n• Effective Access Time (EAT) = (Hit_Rate * (TLB_latency + RAM_latency)) + ((1 - Hit_Rate) * (TLB_latency + 2 * RAM_latency)).\n• 4-Level Paging (x86_64): PGDIR -> P4D -> PUD -> PMD -> PTE allows sparse memory mappings without wasting gigabytes of RAM on contiguous page tables."
      }
    ],
    codeExample: {
      lang: "c",
      title: "Bitwise Virtual Address Translation Calculation (4KB Pages)",
      code: `// Simulating 32-bit hardware MMU address decomposition
#include <stdint.h>
#include <stdio.h>

#define PAGE_SIZE 4096       // 4KB page
#define OFFSET_BITS 12       // log2(4096) = 12 bits
#define OFFSET_MASK 0xFFF    // 12 bits set to 1

void translate_address(uint32_t virtual_addr, uint32_t pfn) {
    uint32_t vpn = virtual_addr >> OFFSET_BITS;
    uint32_t offset = virtual_addr & OFFSET_MASK;
    uint32_t physical_addr = (pfn << OFFSET_BITS) | offset;

    printf("Virtual Address:  0x%08X\\n", virtual_addr);
    printf("Page Number (VPN): %u (0x%X)\\n", vpn, vpn);
    printf("Offset within Page: %u bytes\\n", offset);
    printf("Physical Address: 0x%08X\\n", physical_addr);
}`
    },
    takeaways: [
      "Thrashing occurs when memory is overcommitted: CPU spends more time swapping pages to/from disk than executing user instructions.",
      "Internal Fragmentation: Occurs in paging when process data doesn't align to page boundary (wastes average of Page_Size / 2 bytes per segment).",
      "External Fragmentation: Occurs in segmentation due to variable sized chunks; eliminated by fixed-size paging."
    ],
    externalLinks: [
      { label: "OSTEP: Address Translation & Paging", url: "https://pages.cs.wisc.edu/~remzi/OSTEP/vm-paging.pdf" },
      { label: "OSTEP: Faster Translations (TLBs)", url: "https://pages.cs.wisc.edu/~remzi/OSTEP/vm-tlbs.pdf" }
    ]
  },

  "Page Replacement Algorithms (FIFO, LRU, Optimal)": {
    subject: "Operating Systems",
    title: "Page Replacement Algorithms: FIFO, Belady's Anomaly, LRU & Clock Algorithm",
    readTime: "10 min read",
    prerequisites: ["Virtual Memory, Paging, Segmentation and TLB"],
    overview: "When a Page Fault occurs and all physical memory frames are occupied, the OS page replacement daemon must evict an existing frame. The choice of victim frame directly dictates overall system throughput and disk I/O.",
    keyConcepts: [
      {
        heading: "Overview of Core Replacement Policies",
        body: "• Optimal Algorithm (OPT / Belady's Min): Evicts page that will not be used for the longest period in future. Provably optimal but unachievable in practice because future execution is unknown.\n• FIFO (First-In, First-Out): Evicts oldest page loaded into RAM. Suffers from Belady's Anomaly (allocating more physical frames can paradoxically increase page fault frequency!).\n• LRU (Least Recently Used): Evicts page unused for longest historical period. Exploits temporal locality. Requires hardware timestamping or doubly-linked list tracking.\n• Clock / Second-Chance Algorithm: Practical approximation of LRU. Uses 1-bit reference bit per frame. Scans frames circular fashion: if bit == 0, evict; if bit == 1, reset to 0 and move hand."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Least Recently Used (LRU) Page Replacement Simulation",
      code: `def simulate_lru_page_faults(pages, capacity):
    """
    Simulates LRU page replacement and counts total page faults.
    """
    frames = []
    faults = 0

    for page in pages:
        if page not in frames:
            faults += 1
            if len(frames) == capacity:
                frames.pop(0) # Evict least recently used (front)
            frames.append(page)
        else:
            # Hit: move accessed page to most recently used position (end)
            frames.remove(page)
            frames.append(page)

    return faults`
    },
    takeaways: [
      "Belady's Anomaly occurs in FIFO because FIFO does not possess the Stack Property (where the set of pages in N frames is always a subset of N+1 frames).",
      "LRU and Optimal algorithms satisfy the Stack Property and never exhibit Belady's Anomaly.",
      "Production OS kernels (Linux) use active/inactive dual LRU lists to resist scan-resistance anomalies (e.g. sequentially reading a 10GB file shouldn't evict working set)."
    ],
    externalLinks: [
      { label: "OSTEP: Beyond Physical Memory - Replacement Policies", url: "https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys-policy.pdf" },
      { label: "GeeksforGeeks: Page Replacement Algorithms in OS", url: "https://www.geeksforgeeks.org/page-replacement-algorithms-in-operating-systems/" }
    ]
  },

  // ==========================================================================
  // DISCIPLINE 2: DATABASE MANAGEMENT SYSTEMS
  // ==========================================================================
  "ER Modeling, Keys & Relational Schema Mapping": {
    subject: "Database Management Systems",
    title: "Entity-Relationship Modeling, Key Constraints & Schema Reduction",
    readTime: "9 min read",
    prerequisites: ["Set Theory Basics"],
    overview: "Entity-Relationship (ER) modeling converts ambiguous real-world requirements into formal entities, attributes, and relationships, which reduce directly into normalized relational database schemas with primary and foreign key constraints.",
    keyConcepts: [
      {
        heading: "Key Types & Relational Integrity Constraints",
        body: "• Super Key: Any attribute set uniquely identifying a tuple in relation R.\n• Candidate Key: Minimal Super Key containing no redundant attributes.\n• Primary Key: Selected candidate key to identify tuples; cannot contain NULL.\n• Foreign Key: Attribute referencing a primary or candidate key in another table, enforcing Referential Integrity."
      },
      {
        heading: "Cardinality Ratio & Relationship Mapping Rules",
        body: "• 1:1 Relationship: Embed primary key of one table as foreign key in the other table, or merge into single relation if total participation holds on both sides.\n• 1:N Relationship: Embed the primary key of the '1' side as a foreign key on the 'N' side.\n• M:N Relationship: Requires an associative junction table with compound primary key formed by foreign keys from both participating relations."
      }
    ],
    codeExample: {
      lang: "sql",
      title: "Relational Schema Generation with Constraints in PostgreSQL",
      code: `CREATE TABLE departments (
    dept_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE professors (
    prof_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    dept_id INT REFERENCES departments(dept_id) ON DELETE RESTRICT
);

-- M:N Junction Table with Composite Primary Key
CREATE TABLE course_enrollments (
    student_id INT REFERENCES students(id) ON DELETE CASCADE,
    course_id INT REFERENCES courses(id) ON DELETE CASCADE,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id, course_id)
);`
    },
    takeaways: [
      "ON DELETE CASCADE deletes child rows automatically; ON DELETE RESTRICT prevents parent deletion if children exist.",
      "Weak Entity: Entity that cannot be uniquely identified without borrowing primary key from an identifying owner entity (e.g. Course Dependents).",
      "Surrogate Key: System-generated artificial key (UUID/BigSerial) used to decouple internal relational integrity from volatile natural business keys."
    ],
    externalLinks: [
      { label: "Stanford DBMS: Relational Design Theory", url: "https://web.stanford.edu/class/cs145/" },
      { label: "PostgreSQL Official Documentation: DDL Constraints", url: "https://www.postgresql.org/docs/current/ddl-constraints.html" }
    ]
  },

  "Relational Algebra & Advanced SQL Query Optimization": {
    subject: "Database Management Systems",
    title: "Relational Algebra Operators, Query Execution Trees & Cost-Based Optimization",
    readTime: "11 min read",
    prerequisites: ["ER Modeling, Keys & Relational Schema Mapping"],
    overview: "Relational Algebra provides the mathematical foundations for SQL queries. Modern database engines parse declarative SQL into procedural Relational Algebra operator trees and apply heuristic rewriting and cost-based plan generation.",
    keyConcepts: [
      {
        heading: "Fundamental Relational Algebra Operators",
        body: "• Selection (σ): Selects subset of tuples satisfying predicate σ_P(R).\n• Projection (π): Extracts specified column attributes π_A1,A2(R).\n• Cartesian Product (×): Combines every tuple of R with every tuple of S.\n• Natural Join (⨝): Equality join on common attribute names followed by duplicate column removal.\n• Set Operations: Union (∪), Intersection (∩), Set Difference (-). Relations must be union-compatible (identical arity and compatible domains)."
      },
      {
        heading: "Query Optimization Heuristics & Execution Plans",
        body: "• Push Projections Down: Drop unused columns as early as possible to minimize memory buffer usage.\n• Push Selections Down: Filter rows before expensive Joins to drastically shrink intermediate tuple cardinalities.\n• Join Algorithms: Nested Loop Join (O(M*N), fast for tiny outer tables with indexes), Hash Join (O(M+N), builds in-memory hash table), and Merge Join (O(M log M + N log N), optimal if tables are pre-sorted on join key)."
      }
    ],
    codeExample: {
      lang: "sql",
      title: "Analyzing Query Execution Plans with PostgreSQL EXPLAIN ANALYZE",
      code: `-- Analyze whether PostgreSQL uses Hash Join or Index Scan
EXPLAIN (ANALYZE, BUFFERS, COSTS)
SELECT s.name, c.title
FROM students s
JOIN course_enrollments ce ON s.id = ce.student_id
JOIN courses c ON ce.course_id = c.id
WHERE s.department = 'Computer Science'
  AND ce.enrolled_at > '2026-01-01';`
    },
    takeaways: [
      "Selectivity: Fraction of rows satisfying a predicate. High selectivity encourages index scans; low selectivity triggers sequential scans.",
      "EXPLAIN shows estimated optimizer cost based on statistics (ANALYZE table); EXPLAIN ANALYZE actually executes the query to report real runtime.",
      "Correlated Subqueries execute once per outer row (O(N^2)); optimize by rewriting into JOINs or CTEs (Common Table Expressions)."
    ],
    externalLinks: [
      { label: "PostgreSQL: Using EXPLAIN for Query Optimization", url: "https://www.postgresql.org/docs/current/using-explain.html" },
      { label: "Use The Index, Luke! - SQL Indexing Guide", url: "https://use-the-index-luke.com/" }
    ]
  },

  "Functional Dependencies & 1NF, 2NF, 3NF Normalization": {
    subject: "Database Management Systems",
    title: "Functional Dependencies, Armstrong's Axioms & Normal Forms (1NF, 2NF, 3NF)",
    readTime: "12 min read",
    prerequisites: ["Relational Algebra & Advanced SQL Query Optimization"],
    overview: "Normalization is the systematic process of organizing relational schemas to eliminate data redundancy, insertion anomalies, update anomalies, and deletion anomalies while preserving functional dependencies.",
    keyConcepts: [
      {
        heading: "Functional Dependencies & Armstrong's Axioms",
        body: "A Functional Dependency X -> Y states that if two tuples agree on attribute X, they must agree on attribute Y.\n• Reflexivity: If Y ⊆ X, then X -> Y.\n• Augmentation: If X -> Y, then XZ -> YZ.\n• Transitivity: If X -> Y and Y -> Z, then X -> Z.\n• Derived Rules: Union, Decomposition, Pseudo-transitivity."
      },
      {
        heading: "Normal Form Hierarchy",
        body: "• 1NF: All attribute values must be atomic (no multi-valued lists or nested sets).\n• 2NF: In 1NF and no non-prime attribute is partially dependent on any candidate key (eliminates Partial Dependencies).\n• 3NF: In 2NF and no non-prime attribute is transitively dependent on candidate keys. Formal condition: For every non-trivial FD X -> Y, either X is a Super Key or Y is a Prime Attribute."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Attribute Closure (X+) Calculator to Determine Candidate Keys",
      code: `def compute_attribute_closure(attributes, fds, X):
    """
    Computes X+ (closure of attribute set X under functional dependencies fds).
    fds: list of tuples (set(LHS), set(RHS))
    """
    closure = set(X)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if lhs.issubset(closure) and not rhs.issubset(closure):
                closure.update(rhs)
                changed = True
    return closure

# Example: Relation R(A, B, C, D) with FDs: A->B, B->C, C->D
# Closure of {A} -> {A, B, C, D} => A is a Candidate Key!`
    },
    takeaways: [
      "Lossless Decomposition: Decomposition of R into R1 and R2 is lossless if and only if (R1 ∩ R2) -> R1 or (R1 ∩ R2) -> R2.",
      "Dependency Preservation: Enforces that all original FDs can be checked using individual decomposed tables without expensive multi-table joins.",
      "3NF always guarantees both lossless join and dependency preservation, whereas BCNF may sacrifice dependency preservation."
    ],
    externalLinks: [
      { label: "Stanford CS145: Relational Design Theory & Normal Forms", url: "https://web.stanford.edu/class/cs145/notes/normal-forms.pdf" },
      { label: "GeeksforGeeks: Normal Forms in DBMS", url: "https://www.geeksforgeeks.org/normal-forms-in-dbms/" }
    ]
  },

  "Boyce-Codd Normal Form (BCNF) & Lossless Decomposition": {
    subject: "Database Management Systems",
    title: "Boyce-Codd Normal Form (BCNF) & Minimal Cover Decomposition",
    readTime: "10 min read",
    prerequisites: ["Functional Dependencies & 1NF, 2NF, 3NF Normalization"],
    overview: "BCNF is a stricter variant of 3NF that eliminates all anomalies arising from functional dependencies. A relation is in BCNF if for every non-trivial dependency X -> Y, X is strictly a Super Key.",
    keyConcepts: [
      {
        heading: "BCNF Definition vs 3NF",
        body: "In 3NF, the condition for X -> Y allows Y to be a prime attribute even if X is not a super key. BCNF disallows this loophole: EVERY determinant X must be a Super Key. If a relation has overlapping candidate keys, it can be in 3NF without being in BCNF."
      },
      {
        heading: "BCNF Decomposition Algorithm",
        body: "1. Identify an FD X -> Y that violates BCNF (X is not a super key).\n2. Compute X+ (attribute closure of X).\n3. Decompose relation R into R1 = X+ and R2 = (R - X+) ∪ X.\n4. Recursively verify and decompose R1 and R2 until all sub-relations satisfy BCNF.\n5. Property: Decomposition is guaranteed to be Lossless, but may not preserve dependencies."
      }
    ],
    codeExample: {
      lang: "sql",
      title: "Resolving BCNF Violation via Table Decomposition",
      code: `-- Violating Schema: Enrollments(student, course, professor)
-- FDs: (student, course) -> professor; professor -> course
-- 'professor' is not a super key, violating BCNF!

-- Decomposed BCNF Normalized Schemas:
CREATE TABLE professor_courses (
    professor VARCHAR(100) PRIMARY KEY,
    course VARCHAR(100) NOT NULL
);

CREATE TABLE student_professors (
    student VARCHAR(100) NOT NULL,
    professor VARCHAR(100) REFERENCES professor_courses(professor),
    PRIMARY KEY (student, professor)
);`
    },
    takeaways: [
      "Any relation with exactly two attributes is trivially in BCNF.",
      "If preserving functional dependencies without joining tables is mandatory, architects prefer 3NF over BCNF.",
      "Minimal Cover (Canonical Cover): An irreducible equivalent set of functional dependencies without redundant FDs or extraneous attributes."
    ],
    externalLinks: [
      { label: "GeeksforGeeks: Boyce-Codd Normal Form (BCNF)", url: "https://www.geeksforgeeks.org/boyce-codd-normal-form-bcnf/" },
      { label: "Carnegie Mellon 15-445: Database Design Theory", url: "https://15445.courses.cs.cmu.edu/" }
    ]
  },

  "Storage Engines, B-Trees and B+ Tree Indexing": {
    subject: "Database Management Systems",
    title: "Storage Engines, Disk Pages, B-Trees and B+ Tree Indexes",
    readTime: "12 min read",
    prerequisites: ["Relational Algebra & Advanced SQL Query Optimization"],
    overview: "Relational database engines persist data in fixed-size disk blocks (typically 8KB). B+ Trees are balanced multi-way search trees optimized for block storage, offering O(log N) point queries and O(log N + K) contiguous range scans.",
    keyConcepts: [
      {
        heading: "B-Tree vs B+ Tree Structural Invariants",
        body: "• B-Tree: Keys and data pointers reside in both internal and leaf nodes. Range queries require in-order tree traversal.\n• B+ Tree: Internal nodes store only routing search keys; ALL data records (or heap row pointers) reside strictly in leaf nodes.\n• Leaf Node Linking: All B+ Tree leaf nodes are linked via a doubly-linked list, enabling extremely fast sequential range scans without backtracking up the tree.\n• High Fan-Out: With 8KB block size and 16-byte keys, a B+ Tree node has fanout > 500, allowing a 3-level tree to index over 125 million records in memory."
      },
      {
        heading: "Clustered vs Non-Clustered Indexes",
        body: "• Clustered Index (Primary Index): Dictates physical row order on disk (e.g. InnoDB clustered index on Primary Key). Only one per table.\n• Non-Clustered Index (Secondary Index): Separate B+ Tree whose leaf nodes store secondary keys mapped to Primary Key values (requiring a secondary index lookup + clustered index point traversal)."
      }
    ],
    codeExample: {
      lang: "sql",
      title: "Index Creation & Covering Index Pattern in PostgreSQL",
      code: `-- High-performance Covering Index (Index-Only Scan)
CREATE INDEX idx_student_dept_gpa
ON students (department, gpa DESC)
INCLUDE (name, email);

-- This query resolves directly in the B+ Tree without reading the heap table!
SELECT name, email
FROM students
WHERE department = 'Computer Science' AND gpa >= 3.8;`
    },
    takeaways: [
      "Slotted Page Architecture: Database disk pages store header with slot pointers growing downward, while tuple data grows upward from page bottom.",
      "Index-Only Scan: Occurs when all projected and filtered columns reside directly inside the secondary index tree, bypassing table heap disk I/O.",
      "Buffer Pool Manager: Caches disk pages in RAM using LRU/2Q replacement policies to minimize physical storage operations."
    ],
    externalLinks: [
      { label: "CMU 15-445: B+ Tree Index Internals", url: "https://15445.courses.cs.cmu.edu/fall2022/slides/08-trees.pdf" },
      { label: "PostgreSQL B-Tree Index Implementation", url: "https://www.postgresql.org/docs/current/btree-intro.html" }
    ]
  },

  "ACID Properties & Transaction Schedules (Serializability)": {
    subject: "Database Management Systems",
    title: "ACID Guarantees, Conflict Serializability & Precedence Graphs",
    readTime: "11 min read",
    prerequisites: ["Storage Engines, B-Trees and B+ Tree Indexing"],
    overview: "A Transaction is an atomic sequence of read and write database operations. The ACID properties guarantee database integrity despite hardware crashes, power outages, and high concurrency.",
    keyConcepts: [
      {
        heading: "The ACID Triad and Implementation Mechanisms",
        body: "• Atomicity: All operations complete or none do. Implemented via Write-Ahead Logging (WAL) and undo logs.\n• Consistency: Database transitions from one valid state satisfying all invariants to another.\n• Isolation: Concurrently executing transactions cannot see intermediate uncommitted states. Implemented via 2PL or MVCC.\n• Durability: Committed changes survive immediate server power loss. Implemented via fsync on WAL disk buffers."
      },
      {
        heading: "Conflict Serializability & Precedence Graphs",
        body: "Two operations conflict if they belong to different transactions, access the same data item, and at least one is a Write.\n• Conflict Equivalent: Schedule S1 can be transformed into S2 by swapping non-conflicting adjacent operations.\n• Conflict Serializable: Schedule is conflict-equivalent to some serial schedule.\n• Precedence Graph Testing: Draw directed edge Ti -> Tj if an operation of Ti conflicts with and precedes an operation of Tj. A schedule is conflict serializable if and only if the precedence graph contains NO CYCLES."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Conflict Serializability Cycle Detection via Directed Graph",
      code: `def is_conflict_serializable(transactions, schedule):
    """
    Constructs precedence graph from schedule of operations [('R', 'T1', 'X'), ('W', 'T2', 'X'), ...]
    Returns True if acyclic (Conflict Serializable).
    """
    graph = {t: set() for t in transactions}
    for i in range(len(schedule)):
        op1, t1, x1 = schedule[i]
        for j in range(i + 1, len(schedule)):
            op2, t2, x2 = schedule[j]
            if t1 != t2 and x1 == x2 and ('W' in (op1, op2)):
                graph[t1].add(t2)

    # Cycle detection using DFS
    visited = {}
    def has_cycle(node):
        visited[node] = 1 # In progress
        for neighbor in graph[node]:
            if visited.get(neighbor) == 1:
                return True
            if neighbor not in visited and has_cycle(neighbor):
                return True
        visited[node] = 2 # Finished
        return False

    return not any(has_cycle(t) for t in transactions if t not in visited)`
    },
    takeaways: [
      "View Serializability is strictly weaker than Conflict Serializability; verifying View Serializability is NP-Complete.",
      "Dirty Read (G0): T2 reads data written by uncommitted T1; T1 subsequently aborts.",
      "Non-Repeatable Read (G1): T1 reads item X; T2 updates X and commits; T1 re-reads X and observes changed value.",
      "Phantom Read (G2): T1 executes range query; T2 inserts matching row and commits; T1 repeats range query and observes new phantom row."
    ],
    externalLinks: [
      { label: "CMU 15-445: Concurrency Control Theory", url: "https://15445.courses.cs.cmu.edu/fall2022/slides/16-concurrencycontrol.pdf" },
      { label: "PostgreSQL: Transaction Isolation Levels", url: "https://www.postgresql.org/docs/current/transaction-iso.html" }
    ]
  },

  "Concurrency Control (Two-Phase Locking & Timestamp Ordering)": {
    subject: "Database Management Systems",
    title: "Concurrency Control: Two-Phase Locking (2PL), Strict 2PL & MVCC",
    readTime: "11 min read",
    prerequisites: ["ACID Properties & Transaction Schedules (Serializability)"],
    overview: "Concurrency control protocols arbitrate simultaneous database accesses to enforce serializability while maximizing transaction throughput. Modern engines utilize Strict 2PL or Multi-Version Concurrency Control (MVCC).",
    keyConcepts: [
      {
        heading: "Two-Phase Locking (2PL) Protocol",
        body: "• Growing Phase: Transaction acquires Shared (S) and Exclusive (X) locks; cannot release any lock.\n• Shrinking Phase: Transaction releases locks; cannot acquire any new lock.\n• Guarantee: 2PL guarantees Conflict Serializability, but is vulnerable to cascading rollbacks and deadlocks.\n• Strict 2PL (Rigorous 2PL): Holds all Exclusive locks until transaction COMMIT/ABORT. Completely eliminates cascading aborts."
      },
      {
        heading: "Multi-Version Concurrency Control (MVCC)",
        body: "• Employed by PostgreSQL, MySQL (InnoDB), and Oracle: 'Readers never block writers, and writers never block readers.'\n• Each row update creates a new version with creation timestamp (xmin) and expiration timestamp (xmax).\n• Snapshots: A transaction reads the latest row version committed prior to the transaction's snapshot creation."
      }
    ],
    codeExample: {
      lang: "sql",
      title: "Explicit Locking and Deadlock Demonstration in PostgreSQL",
      code: `-- Transaction 1
BEGIN;
SELECT * FROM accounts WHERE id = 1 FOR UPDATE;
-- Simulates processing
SELECT * FROM accounts WHERE id = 2 FOR UPDATE; -- Blocks if T2 holds lock!
COMMIT;

-- Transaction 2 (Acquiring in inverted order causes Deadlock)
BEGIN;
SELECT * FROM accounts WHERE id = 2 FOR UPDATE;
SELECT * FROM accounts WHERE id = 1 FOR UPDATE; -- Deadlock detected!
COMMIT;`
    },
    takeaways: [
      "Deadlock handling in databases: Wait-Die (non-preemptive older waits) vs Wound-Wait (preemptive older wounds younger).",
      "MVCC Vacuuming: Dead row versions (tuples where xmax is older than all running transactions) must be purged via AUTOVACUUM.",
      "Serialization Anomalies: Write Skew can occur under Snapshot Isolation (SI); solved by Serialized Snapshot Isolation (SSI)."
    ],
    externalLinks: [
      { label: "CMU 15-445: Two-Phase Locking Protocol", url: "https://15445.courses.cs.cmu.edu/fall2022/slides/17-twophaselocking.pdf" },
      { label: "PostgreSQL Internals: MVCC and Vacuuming", url: "https://www.postgresql.org/docs/current/mvcc.html" }
    ]
  },

  // ==========================================================================
  // DISCIPLINE 3: COMPUTER NETWORKS
  // ==========================================================================
  "OSI & TCP/IP Layered Architecture": {
    subject: "Computer Networks",
    title: "OSI 7-Layer Reference Model & TCP/IP Protocol Suite",
    readTime: "9 min read",
    prerequisites: ["Data Communication Basics"],
    overview: "Computer networks organize distributed communication using layered abstractions. The theoretical OSI 7-Layer model and pragmatic TCP/IP 4-Layer model standardize encapsulation, routing, and reliable end-to-end transport.",
    keyConcepts: [
      {
        heading: "OSI 7-Layer Functional Responsibilities",
        body: "1. Physical: Raw bit transmission over optical/copper/wireless media.\n2. Data Link: Node-to-node framing, MAC addressing, error detection (CRC).\n3. Network: Logical host-to-host addressing (IP), path determination, packet routing.\n4. Transport: End-to-end process-to-process delivery, port demultiplexing, flow & congestion control.\n5. Session: Session synchronization and checkpointing.\n6. Presentation: Data representation, syntax conversion, compression, encryption (TLS).\n7. Application: User-facing network services (HTTP, DNS, SMTP, SSH)."
      },
      {
        heading: "Encapsulation & Decapsulation PDU Terminology",
        body: "• Application Layer: Message / Data\n• Transport Layer: Segment (TCP) or Datagram (UDP)\n• Network Layer: Packet (IP header + payload)\n• Data Link Layer: Frame (MAC header + payload + CRC trailer)\n• Physical Layer: Bits on physical medium"
      }
    ],
    codeExample: {
      lang: "python",
      title: "Raw Socket Ethernet Frame & IP Header Parsing in Python",
      code: `import socket
import struct

def parse_ethernet_frame(raw_data):
    """Parses destination MAC, source MAC, and EtherType."""
    dest_mac, src_mac, eth_proto = struct.unpack('! 6s 6s H', raw_data[:14])
    def format_mac(b):
        return ':'.join(f'{x:02x}' for x in b)
    return format_mac(dest_mac), format_mac(src_mac), socket.htons(eth_proto), raw_data[14:]

def parse_ipv4_packet(data):
    """Extracts IPv4 header fields (TTL, Protocol, Source, Dest)."""
    header = struct.unpack('!BBHHHBBH4s4s', data[:20])
    src_ip = socket.inet_ntoa(header[8])
    dest_ip = socket.inet_ntoa(header[9])
    protocol = header[6] # 6 = TCP, 17 = UDP
    return src_ip, dest_ip, protocol`
    },
    takeaways: [
      "Routers operate up to Layer 3 (Network Layer); Switches operate at Layer 2 (Data Link); Repeaters/Hubs at Layer 1.",
      "Multiplexing: The transport port number directs incoming data segments to the exact listening process socket.",
      "MTU (Maximum Transmission Unit): Maximum size of an Ethernet frame payload (standard 1500 bytes)."
    ],
    externalLinks: [
      { label: "Kurose & Ross: Computer Networking - A Top-Down Approach", url: "https://gaia.cs.umass.edu/kurose_ross/" },
      { label: "RFC 791: Internet Protocol Specification", url: "https://datatracker.ietf.org/doc/html/rfc791" }
    ]
  },

  "Framing, Error Detection (CRC) & MAC Protocols (CSMA/CD)": {
    subject: "Computer Networks",
    title: "Framing, Cyclic Redundancy Check (CRC) & Carrier Sense Multiple Access",
    readTime: "10 min read",
    prerequisites: ["OSI & TCP/IP Layered Architecture"],
    overview: "Data link protocols package raw physical bit streams into discrete frames, verify bit integrity across noisy channels, and coordinate shared transmission medium access without destructive packet collisions.",
    keyConcepts: [
      {
        heading: "Cyclic Redundancy Check (CRC) Mathematics",
        body: "• CRC treats bit strings as polynomial coefficients over Galois Field GF(2) arithmetic (modulo-2 division without carries).\n• Generator Polynomial G(x) of degree r: Sender appends r zeros to payload M(x) and divides by G(x).\n• The resulting remainder R(x) is appended as the frame trailer. Receiver divides incoming frame by G(x); non-zero remainder indicates corrupt bits."
      },
      {
        heading: "CSMA/CD (Carrier Sense Multiple Access with Collision Detection)",
        body: "• Carrier Sense: Listen before transmit ('Polite conversation').\n• Collision Detection: Listen while transmitting; abort immediately if signal voltage doubles.\n• Exponential Backoff: After k-th collision, pick random backoff slot r ∈ [0, 2^k - 1] * 51.2μs (max k=10). After 16 failed attempts, drop frame."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Cyclic Redundancy Check (CRC-8) Generator and Verifier",
      code: `def crc8_calculate(data_bytes, poly=0x07):
    """Computes CRC-8 checksum using polynomial x^8 + x^2 + x + 1 (0x07)."""
    crc = 0x00
    for byte in data_bytes:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ poly) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc

data = b"AxonAI-Networks"
checksum = crc8_calculate(data)
# Verification: recalculating over data + checksum returns 0x00!
assert crc8_calculate(data + bytes([checksum])) == 0x00`
    },
    takeaways: [
      "Minimum Frame Size in CSMA/CD: Must be at least 2 * Propagation_Delay * Bandwidth to ensure collision is detected before sender finishes transmission.",
      "Switched Ethernet operates in Full-Duplex mode, effectively eliminating collisions and CSMA/CD on modern wired networks.",
      "CSMA/CA (Collision Avoidance): Used in WiFi (802.11) with RTS/CTS signaling because wireless radios cannot transmit and receive simultaneously on same channel."
    ],
    externalLinks: [
      { label: "Stanford CS144: Networking & Link Layer", url: "https://cs144.github.io/" },
      { label: "IEEE 802.3 Ethernet Standard", url: "https://standards.ieee.org/ieee/802.3/7097/" }
    ]
  },

  "IPv4 / IPv6 Addressing, Subnetting & CIDR": {
    subject: "Computer Networks",
    title: "IPv4 vs IPv6 Addressing, Variable Length Subnet Masking (VLSM) & CIDR",
    readTime: "11 min read",
    prerequisites: ["OSI & TCP/IP Layered Architecture"],
    overview: "Internet Protocol delivers packets host-to-host across disparate networks. Classless Inter-Domain Routing (CIDR) replaced rigid classful addressing to allocate IP space efficiently and aggregate global routing tables.",
    keyConcepts: [
      {
        heading: "CIDR Notation & Subnet Calculation Rules",
        body: "• IPv4 Address: 32 bits divided into Network ID (prefix /n) and Host ID (32 - n bits).\n• Subnet Mask: Binary string of n ones followed by (32 - n) zeros.\n• Network Address: IP & Subnet_Mask (all host bits 0).\n• Directed Broadcast Address: Network Address | (~Subnet_Mask) (all host bits 1).\n• Usable Hosts = 2^(32 - n) - 2 (subtracting Network ID and Broadcast)."
      },
      {
        heading: "IPv4 vs IPv6 Technical Comparison",
        body: "• Address Space: IPv4 has 32 bits (~4.3 billion); IPv6 has 128 bits (3.4 * 10^38 addresses).\n• Header Simplicity: IPv6 has a fixed 40-byte base header; checksum removed to accelerate router throughput.\n• Fragmentation: IPv4 routers fragment packets; IPv6 relies strictly on Path MTU Discovery by source host."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Subnet Calculator in Python (Standard Library ipaddress)",
      code: `import ipaddress

network = ipaddress.ip_network('192.168.10.0/26')

print(f"Network Address:    {network.network_address}")
print(f"Broadcast Address:  {network.broadcast_address}")
print(f"Netmask:            {network.netmask}")
print(f"Usable Host Range:  {network[1]} - {network[-2]}")
print(f"Total Usable Hosts: {network.num_addresses - 2}")`
    },
    takeaways: [
      "Longest Prefix Match: When routing an IP packet, a router selects the routing table entry with the most specific (longest) subnet mask.",
      "NAT (Network Address Translation): Maps multiple private RFC 1918 IPs (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16) to one public IP via port multiplexing (PAT).",
      "IPv6 eliminates the need for NAT, restoring true end-to-end network connectivity."
    ],
    externalLinks: [
      { label: "RFC 4632: Classless Inter-domain Routing (CIDR)", url: "https://datatracker.ietf.org/doc/html/rfc4632" },
      { label: "RFC 8200: Internet Protocol, Version 6 (IPv6) Specification", url: "https://datatracker.ietf.org/doc/html/rfc8200" }
    ]
  },

  "Routing Algorithms (Distance Vector, Link State, OSPF, BGP)": {
    subject: "Computer Networks",
    title: "Routing Protocols: Distance Vector, Link State (OSPF) & Path Vector (BGP)",
    readTime: "12 min read",
    prerequisites: ["IPv4 / IPv6 Addressing, Subnetting & CIDR"],
    overview: "Routing algorithms compute optimal transmission paths across the global internetwork graph. Interior Gateway Protocols (IGPs) route traffic inside an Autonomous System (AS), while Exterior Gateway Protocols (EGPs) connect distinct AS domains.",
    keyConcepts: [
      {
        heading: "Distance Vector vs Link State Routing",
        body: "• Distance Vector (Bellman-Ford / RIP): Routers exchange routing tables only with direct neighbors. Susceptible to Count-to-Infinity anomaly (partially mitigated via Split Horizon and Poison Reverse).\n• Link State (Dijkstra / OSPF): Every router floods Link State Advertisements (LSAs) so every router builds an identical global topology map and independently executes Dijkstra's Shortest Path First algorithm."
      },
      {
        heading: "BGP (Border Gateway Protocol) & Autonomous Systems",
        body: "• BGP is the Path Vector routing protocol running the global Internet backbone.\n• Prevents routing loops by transmitting the complete sequence of Autonomous System numbers (AS-Path).\n• Routing decisions are governed by business peering policies and multi-exit discriminators (MED), not solely shortest hop counts."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Dijkstra's Link State Shortest Path Algorithm for Routing Tables",
      code: `import heapq

def compute_ospf_routes(graph, source_router):
    """
    graph: dict of {router: [(neighbor, cost), ...]}
    Returns: routing table mapping destination to shortest cost and next hop
    """
    distances = {node: float('inf') for node in graph}
    next_hops = {node: None for node in graph}
    distances[source_router] = 0

    # Priority queue stores (cost, current_node, first_hop)
    pq = [(0, source_router, None)]

    while pq:
        curr_dist, u, first_hop = heapq.heappop(pq)
        if curr_dist > distances[u]:
            continue

        for v, cost in graph[u]:
            alt = curr_dist + cost
            if alt < distances[v]:
                distances[v] = alt
                next_hops[v] = first_hop if first_hop is not None else v
                heapq.heappush(pq, (alt, v, next_hops[v]))

    return {dst: (distances[dst], next_hops[dst]) for dst in graph}`
    },
    takeaways: [
      "OSPF scales to massive enterprise topologies by partitioning routers into Areas (Area 0 is the mandatory Backbone Area).",
      "Split Horizon: A router never advertises a route back out the same interface through which it learned that route.",
      "BGP Hijacking occurs when a malicious or misconfigured AS erroneously advertises IP prefixes it doesn't own."
    ],
    externalLinks: [
      { label: "RFC 2328: OSPF Version 2", url: "https://datatracker.ietf.org/doc/html/rfc2328" },
      { label: "RFC 4271: Border Gateway Protocol 4 (BGP-4)", url: "https://datatracker.ietf.org/doc/html/rfc4271" }
    ]
  },

  "TCP vs UDP: 3-Way Handshake & Flow Control (Sliding Window)": {
    subject: "Computer Networks",
    title: "TCP vs UDP, 3-Way Handshake, Connection Teardown & Sliding Window Flow Control",
    readTime: "11 min read",
    prerequisites: ["OSI & TCP/IP Layered Architecture"],
    overview: "TCP provides connection-oriented, reliable, ordered, byte-stream delivery with flow and congestion control. UDP provides lightweight, connectionless, unreliable datagram delivery prioritizing low latency over delivery guarantees.",
    keyConcepts: [
      {
        heading: "TCP 3-Way Handshake & 4-Way Teardown",
        body: "• Handshake: 1. Client sends SYN (seq=x) -> 2. Server responds SYN-ACK (seq=y, ack=x+1) -> 3. Client sends ACK (seq=x+1, ack=y+1).\n• Teardown: 1. FIN -> 2. ACK -> 3. FIN -> 4. ACK.\n• TIME_WAIT State: Client waits 2 * Maximum Segment Lifetime (2MSL, typically 60-120s) to guarantee delayed duplicate segments expire and the final ACK was received."
      },
      {
        heading: "Sliding Window Flow Control",
        body: "• Flow Control prevents a fast sender from overwhelming a slow receiver's buffer space.\n• Receiver advertises current free buffer capacity via the 16-bit Window Size field in TCP header (rwnd).\n• Sender transmits up to min(rwnd, cwnd) bytes without requiring immediate acknowledgment."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Low-Latency UDP vs Reliable TCP Socket Comparison",
      code: `import socket

# 1. Reliable TCP Server Socket
tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
tcp_sock.bind(('127.0.0.1', 8080))
tcp_sock.listen(5)

# 2. Low-Latency UDP Socket (DNS, VoIP, Gaming)
udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
udp_sock.bind(('127.0.0.1', 5353))
# Direct datagram reception without handshake overhead
msg, addr = udp_sock.recvfrom(1024)`
    },
    takeaways: [
      "SYN Flood Attack: Attacker sends massive SYN bursts with spoofed IPs, exhausting server half-open connection backlog. Mitigated via SYN Cookies.",
      "Silly Window Syndrome: Occurs when sender transmits tiny chunks or receiver announces tiny window increments. Solved via Nagle's Algorithm (sender) and Clark's Solution (receiver).",
      "TCP Cumulative Acknowledgment: ACK n confirms receipt of all bytes up to byte n - 1."
    ],
    externalLinks: [
      { label: "RFC 793: Transmission Control Protocol", url: "https://datatracker.ietf.org/doc/html/rfc793" },
      { label: "RFC 768: User Datagram Protocol", url: "https://datatracker.ietf.org/doc/html/rfc768" }
    ]
  },

  "TCP Congestion Control (Slow Start, Congestion Avoidance)": {
    subject: "Computer Networks",
    title: "TCP Congestion Control: Tahoe, Reno, CUBIC & BBR",
    readTime: "12 min read",
    prerequisites: ["TCP vs UDP: 3-Way Handshake & Flow Control (Sliding Window)"],
    overview: "While Flow Control protects the receiver, Congestion Control protects the intermediate network infrastructure from router buffer saturation and catastrophic packet drop cascades.",
    keyConcepts: [
      {
        heading: "Classical TCP Reno States",
        body: "• Slow Start: Starts with cwnd = 1 MSS. For every ACK received, cwnd doubles every RTT (exponential growth) until reaching Slow Start Threshold (ssthresh).\n• Congestion Avoidance: Once cwnd >= ssthresh, grows linearly: cwnd = cwnd + 1 MSS per RTT (AIMD: Additive Increase, Multiplicative Decrease).\n• Fast Retransmit: Receiving 3 Duplicate ACKs indicates a lost packet. Retransmits missing segment immediately without waiting for retransmission timer (RTO).\n• Fast Recovery: Reduces ssthresh = cwnd / 2 and sets cwnd = ssthresh + 3 MSS, resuming linear growth."
      },
      {
        heading: "Modern Congestion Control: BBR (Bottleneck Bandwidth and RTT)",
        body: "• Traditional TCP equates packet loss with congestion, causing bufferbloat on high-bandwidth links.\n• Google BBR measures actual maximum delivery rate and minimum round-trip time, adjusting pacing rate to operate precisely at the pipe's optimal capacity without overflowing queues."
      }
    ],
    codeExample: {
      lang: "python",
      title: "TCP Reno Congestion Window Simulation",
      code: `def simulate_tcp_reno(rounds, loss_at_round=10):
    cwnd = 1.0
    ssthresh = 16.0
    history = []

    for r in range(1, rounds + 1):
        history.append((r, cwnd))
        if r == loss_at_round:
            # 3 Duplicate ACKs received: Multiplicative Decrease
            ssthresh = max(2.0, cwnd / 2.0)
            cwnd = ssthresh # Fast Recovery
        elif cwnd < ssthresh:
            # Slow Start (Exponential Growth)
            cwnd *= 2.0
        else:
            # Congestion Avoidance (Additive Increase)
            cwnd += 1.0

    return history`
    },
    takeaways: [
      "AIMD (Additive Increase Multiplicative Decrease) is mathematically proven to converge on optimal and fair bandwidth allocation across competing connections.",
      "Bufferbloat: Oversized router buffers delay packet drops, causing massive latency spikes (hundreds of milliseconds) for interactive traffic.",
      "ECN (Explicit Congestion Notification): Allows routers to mark IP headers (CE bit) to signal impending congestion before dropping packets."
    ],
    externalLinks: [
      { label: "RFC 5681: TCP Congestion Control", url: "https://datatracker.ietf.org/doc/html/rfc5681" },
      { label: "ACM Queue: BBR - Congestion-Based Congestion Control", url: "https://queue.acm.org/detail.cfm?id=3022184" }
    ]
  },

  "Application Layer Protocols (DNS, HTTP/2, HTTP/3, TLS/HTTPS)": {
    subject: "Computer Networks",
    title: "Application Layer: DNS Hierarchy, HTTP Evolution & TLS 1.3 Handshake",
    readTime: "11 min read",
    prerequisites: ["TCP vs UDP: 3-Way Handshake & Flow Control (Sliding Window)"],
    overview: "Application layer protocols interface directly with user software. The modern Web stack relies on distributed DNS resolution, HTTP binary multiplexing, and TLS cryptographic integrity.",
    keyConcepts: [
      {
        heading: "DNS (Domain Name System) Hierarchical Resolution",
        body: "1. Client checks local DNS cache and /etc/hosts.\n2. Query dispatched to Recursive Resolver (e.g. 8.8.8.8, 1.1.1.1).\n3. Resolver queries Root Nameserver ('.' zone, 13 root clusters).\n4. Resolver queries TLD Nameserver ('.com', '.edu').\n5. Resolver queries Authoritative Nameserver ('axonai.edu') for A / AAAA / CNAME record.\n6. Primary query over UDP port 53; falls back to TCP port 53 if response exceeds 512 bytes."
      },
      {
        heading: "HTTP Evolution: HTTP/1.1 vs HTTP/2 vs HTTP/3",
        body: "• HTTP/1.1: Plaintext, pipelining suffered from Head-of-Line (HoL) blocking on single TCP connection; required multiple domain sharding.\n• HTTP/2: Binary framing, stream multiplexing over a single TCP connection, HPACK header compression, server push. However, a single dropped TCP packet stalls all streams.\n• HTTP/3: Replaces TCP with QUIC (built over UDP). Provides stream-independent flow control, eliminating TCP-level Head-of-Line blocking, and achieves 0-RTT connection resumption."
      }
    ],
    codeExample: {
      lang: "bash",
      title: "Querying DNS Records and TLS Handshake with dig and OpenSSL",
      code: `# Trace authoritative DNS resolution from root servers
dig +trace axonai.edu A

# Inspect TLS 1.3 handshake, cipher suite, and certificate chain
openssl s_client -connect google.com:443 -tls1_3`
    },
    takeaways: [
      "TLS 1.3 completes cryptographic key negotiation in exactly 1 round-trip (1-RTT) and allows 0-RTT resumption via pre-shared keys.",
      "SNI (Server Name Indication): Extension in Client Hello announcing target hostname in plaintext, allowing one IP to host multiple SSL certificates.",
      "DNS over HTTPS (DoH) / DNS over TLS (DoT): Encrypts DNS lookups to prevent ISP snooping and man-in-the-middle spoofing."
    ],
    externalLinks: [
      { label: "RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3", url: "https://datatracker.ietf.org/doc/html/rfc8446" },
      { label: "RFC 9000: QUIC - A UDP-Based Multiplexed and Secure Transport", url: "https://datatracker.ietf.org/doc/html/rfc9000" }
    ]
  },

  // ==========================================================================
  // DISCIPLINE 4: DATA STRUCTURES & ALGORITHMS
  // ==========================================================================
  "Asymptotic Notations (Big-O, Omega, Theta) & Master Theorem": {
    subject: "Data Structures & Algorithms",
    title: "Asymptotic Complexity, Growth Rates & The Master Theorem",
    readTime: "9 min read",
    prerequisites: ["Discrete Mathematics & Limits"],
    overview: "Asymptotic analysis mathematically describes algorithm time and space efficiency as input size n approaches infinity, isolating algorithm performance from specific hardware benchmarks.",
    keyConcepts: [
      {
        heading: "Formal Definitions of Asymptotic Bounds",
        body: "• Big-O (O): Asymptotic Upper Bound. f(n) = O(g(n)) iff ∃ c > 0, n0 > 0 such that 0 <= f(n) <= c*g(n) for all n >= n0.\n• Big-Omega (Ω): Asymptotic Lower Bound. f(n) = Ω(g(n)) iff ∃ c > 0, n0 > 0 such that 0 <= c*g(n) <= f(n) for all n >= n0.\n• Big-Theta (Θ): Asymptotic Tight Bound. f(n) = Θ(g(n)) iff f(n) = O(g(n)) AND f(n) = Ω(g(n))."
      },
      {
        heading: "The Master Theorem for Divide-and-Conquer Recurrences",
        body: "For recurrences of the form: T(n) = a*T(n/b) + f(n), where a >= 1, b > 1:\n• Case 1: If f(n) = O(n^(log_b(a) - ε)) for some ε > 0, then T(n) = Θ(n^(log_b(a))).\n• Case 2: If f(n) = Θ(n^(log_b(a)) * log^k(n)), then T(n) = Θ(n^(log_b(a)) * log^(k+1)(n)).\n• Case 3: If f(n) = Ω(n^(log_b(a) + ε)) and regularity condition a*f(n/b) <= c*f(n) holds, then T(n) = Θ(f(n))."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Applying Master Theorem to Common Recurrences",
      code: `"""
1. Merge Sort:
   T(n) = 2T(n/2) + O(n)
   a=2, b=2 => log_b(a) = log_2(2) = 1.
   f(n) = n^1 => Case 2 with k=0.
   Result: T(n) = Θ(n log n)

2. Binary Search:
   T(n) = T(n/2) + O(1)
   a=1, b=2 => log_2(1) = 0.
   f(n) = n^0 => Case 2 with k=0.
   Result: T(n) = Θ(log n)

3. Strassen's Matrix Multiplication:
   T(n) = 7T(n/2) + O(n^2)
   a=7, b=2 => log_2(7) ≈ 2.807.
   f(n) = n^2 => Case 1.
   Result: T(n) = Θ(n^2.807)
"""`
    },
    takeaways: [
      "Little-o and Little-omega represent strictly non-tight asymptotic bounds (f(n) grows strictly slower / faster than g(n)).",
      "Amortized Analysis (Accounting & Potential Methods): Evaluates average running time per operation over a worst-case sequence of operations (e.g. dynamic array doubling is O(1) amortized).",
      "Master Theorem cannot be applied if: 'a' is not constant, 'b' <= 1, or f(n) is not polynomial."
    ],
    externalLinks: [
      { label: "MIT 6.006: Introduction to Algorithms - Asymptotics", url: "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/" },
      { label: "CLRS: Introduction to Algorithms", url: "https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/" }
    ]
  },

  "Arrays, Linked Lists, Stacks & Queues Implementations": {
    subject: "Data Structures & Algorithms",
    title: "Linear Data Structures: Contiguous vs Pointer-Based Implementations",
    readTime: "10 min read",
    prerequisites: ["Asymptotic Notations (Big-O, Omega, Theta) & Master Theorem"],
    overview: "Linear data structures organize items sequentially. Arrays offer cache-friendly O(1) random access but static capacity; Linked Lists provide O(1) insert/delete at known nodes with pointer overhead; Stacks enforce LIFO; Queues enforce FIFO.",
    keyConcepts: [
      {
        heading: "Memory Locality & Hardware Prefetching",
        body: "• Arrays store elements in contiguous physical memory, maximizing spatial locality and hardware cache prefetching.\n• Linked lists scatter node allocations across the heap, incurring CPU cache misses on every pointer dereference.\n• Dynamic Array Resizing: When capacity doubles, copying n elements takes O(n), but amortized cost over n insertions is strictly O(1)."
      },
      {
        heading: "Stack & Queue Invariants",
        body: "• Stack: LIFO (Last-In, First-Out). Applications: Call stack, DFS, expression evaluation, monotonic stack for next greater element.\n• Queue: FIFO (First-In, First-Out). Applications: BFS, print spooling, CPU task scheduling.\n• Deque (Double-Ended Queue): Supports O(1) pushes and pops at both ends (underpins Python collections.deque)."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Monotonic Decreasing Stack for Next Greater Element (O(N) Time)",
      code: `def next_greater_element(nums):
    """
    Finds the next greater element for each index in O(N) time.
    """
    result = [-1] * len(nums)
    stack = [] # Stores indices

    for i, val in enumerate(nums):
        # Maintain monotonic decreasing invariant in stack
        while stack and nums[stack[-1]] < val:
            prev_idx = stack.pop()
            result[prev_idx] = val
        stack.append(i)

    return result`
    },
    takeaways: [
      "Linked List cycle detection: Floyd's Tortoise and Hare algorithm detects loops in O(N) time and O(1) auxiliary space.",
      "Circular Buffer Queue: Eliminates array shifting overhead by wrapping head and tail indices modulo capacity.",
      "Memory Overhead: A 64-bit Singly Linked List node stores an 8-byte pointer alongside data; an array stores purely data."
    ],
    externalLinks: [
      { label: "GeeksforGeeks: Linear Data Structures", url: "https://www.geeksforgeeks.org/data-structures/" },
      { label: "MIT OpenCourseWare: Memory Models and Linear Structures", url: "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/" }
    ]
  },

  "Binary Search Trees, AVL Trees & Red-Black Tree Balancing": {
    subject: "Data Structures & Algorithms",
    title: "Self-Balancing Binary Search Trees: AVL Trees & Red-Black Invariants",
    readTime: "12 min read",
    prerequisites: ["Arrays, Linked Lists, Stacks & Queues Implementations"],
    overview: "Unbalanced BSTs degrade to O(N) linear linked lists on sorted inputs. Self-balancing trees apply local tree rotations to guarantee O(log N) worst-case search, insertion, and deletion bounds.",
    keyConcepts: [
      {
        heading: "AVL Tree Invariant & Rotations",
        body: "• Balance Factor (BF) = Height(Left_Subtree) - Height(Right_Subtree).\n• Strict Balance Invariant: |BF| <= 1 for every node in the tree.\n• Rotations: LL (Right Rotate), RR (Left Rotate), LR (Left then Right), RL (Right then Left).\n• AVL trees are more rigidly balanced than Red-Black trees, making them faster for read-heavy workloads."
      },
      {
        heading: "Red-Black Tree Properties (C++ std::map, Java TreeMap)",
        body: "1. Every node is either RED or BLACK.\n2. The root is always BLACK.\n3. Every leaf (NIL) is BLACK.\n4. If a node is RED, both its children must be BLACK (No consecutive Red nodes).\n5. Every simple path from a node to descendant leaves contains identical number of Black nodes (Black-Height)."
      }
    ],
    codeExample: {
      lang: "python",
      title: "AVL Tree Right and Left Rotation Implementation",
      code: `class AVLNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1

def right_rotate(y):
    x = y.left
    T2 = x.right
    # Perform rotation
    x.right = y
    y.left = T2
    # Update heights
    y.height = 1 + max(get_height(y.left), get_height(y.right))
    x.height = 1 + max(get_height(x.left), get_height(x.right))
    return x # New root

def get_height(node):
    return node.height if node else 0`
    },
    takeaways: [
      "Maximum height of an AVL tree with N nodes is ~1.44 * log2(N); Red-Black tree maximum height is 2 * log2(N + 1).",
      "Red-Black trees require at most 2 rotations on insertion and 3 rotations on deletion, making them faster for write-heavy workloads.",
      "In-order traversal of any valid BST yields elements in strictly sorted ascending order."
    ],
    externalLinks: [
      { label: "CLRS Chapter 13: Red-Black Trees", url: "https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/" },
      { label: "USFCA: Interactive AVL Tree Visualization", url: "https://www.cs.usfca.edu/~galles/visualization/AVLtree.html" }
    ]
  },

  "Binary Heaps, Priority Queues & HeapSort Algorithm": {
    subject: "Data Structures & Algorithms",
    title: "Binary Heaps, Priority Queues, Heapify & HeapSort",
    readTime: "10 min read",
    prerequisites: ["Binary Search Trees, AVL Trees & Red-Black Tree Balancing"],
    overview: "A Binary Heap is a complete binary tree represented compactly in a flat array. Max-Heaps maintain the invariant that parent keys exceed child keys, enabling O(1) peek, O(log N) insert/extract, and in-place O(N log N) HeapSort.",
    keyConcepts: [
      {
        heading: "Array Representation & Math Formulas (0-Indexed)",
        body: "For node at index i:\n• Parent: (i - 1) // 2\n• Left Child: 2*i + 1\n• Right Child: 2*i + 2\n• Leaves reside from index n//2 to n - 1."
      },
      {
        heading: "Build-Heap in O(N) Time (Not O(N log N)!)",
        body: "Bottom-up build-heap invokes sift-down on nodes from index (n//2 - 1) down to 0.\nSumming (h * n / 2^(h+1)) over tree height converges geometrically to O(N), making heap construction remarkably fast compared to N sequential insertions."
      }
    ],
    codeExample: {
      lang: "python",
      title: "In-Place HeapSort Algorithm Implementation",
      code: `def heapify(arr, n, i):
    largest = i
    left = 2 * i + 1
    right = 2 * i + 2

    if left < n and arr[left] > arr[largest]:
        largest = left
    if right < n and arr[right] > arr[largest]:
        largest = right

    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        heapify(arr, n, largest)

def heapsort(arr):
    n = len(arr)
    # 1. Build maxheap in O(N) time
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)

    # 2. Extract elements one by one in O(N log N)
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0] # Swap max to end
        heapify(arr, i, 0)`
    },
    takeaways: [
      "HeapSort is NOT stable: identical keys can have their relative ordering swapped during sift-down operations.",
      "HeapSort runs in O(N log N) time and strictly O(1) auxiliary space, unlike MergeSort (O(N) space) and QuickSort (O(N^2) worst-case).",
      "K-th Largest Element: Solved in O(N log K) time using a Min-Heap of size K."
    ],
    externalLinks: [
      { label: "MIT 6.006: Heaps and HeapSort", url: "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/" },
      { label: "Python heapq Module Internals", url: "https://docs.python.org/3/library/heapq.html" }
    ]
  },

  "Graph Representation, BFS, DFS & Topological Sort": {
    subject: "Data Structures & Algorithms",
    title: "Graph Traversals (BFS, DFS), Cycle Detection & Topological Sorting",
    readTime: "11 min read",
    prerequisites: ["Arrays, Linked Lists, Stacks & Queues Implementations"],
    overview: "Graphs model pairwise relationships between vertices. Breadth-First Search (BFS) explores shortest hops in unweighted graphs; Depth-First Search (DFS) explores reachability and topological ordering in Directed Acyclic Graphs (DAGs).",
    keyConcepts: [
      {
        heading: "Adjacency Matrix vs Adjacency List",
        body: "• Adjacency Matrix: O(V^2) space, O(1) edge lookup. Optimal for dense graphs (|E| ≈ |V|^2).\n• Adjacency List: O(V + E) space, O(degree) edge lookup. Optimal for sparse graphs typical in real-world software systems."
      },
      {
        heading: "Topological Sort (Kahn's Algorithm & DFS Post-Order)",
        body: "A linear ordering of vertices in a DAG such that for every directed edge u -> v, u comes before v.\n• Kahn's Algorithm (BFS): Calculate in-degrees; enqueue all nodes with in-degree 0; dequeue node, append to order, decrement neighbor in-degrees. If output length < |V|, graph has a cycle!\n• DFS Post-Order: Push finished vertices to stack; reverse stack."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Kahn's Algorithm for Topological Sort & Cycle Detection (O(V + E))",
      code: `from collections import deque

def topological_sort_kahns(num_courses, prerequisites):
    """
    prerequisites: list of [course, prereq] meaning prereq -> course
    Returns valid learning pathway or empty list if cyclic.
    """
    adj = {i: [] for i in range(num_courses)}
    in_degree = {i: 0 for i in range(num_courses)}

    for course, prereq in prerequisites:
        adj[prereq].append(course)
        in_degree[course] += 1

    queue = deque([node for node, deg in in_degree.items() if deg == 0])
    order = []

    while queue:
        u = queue.popleft()
        order.append(u)
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)

    return order if len(order) == num_courses else [] # Empty if cycle detected`
    },
    takeaways: [
      "BFS guarantees shortest path in unweighted graphs; DFS does not.",
      "Connected Components: Identified in undirected graphs via Disjoint Set Union (DSU) or single BFS/DFS pass.",
      "Bipartite Graph Testing: Verified via 2-color BFS (graph is bipartite iff it contains no odd-length cycles)."
    ],
    externalLinks: [
      { label: "MIT 6.006: Breadth-First Search & Depth-First Search", url: "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/" },
      { label: "GeeksforGeeks: Topological Sorting", url: "https://www.geeksforgeeks.org/topological-sorting/" }
    ]
  },

  "Shortest Paths (Dijkstra, Bellman-Ford) & Minimum Spanning Trees": {
    subject: "Data Structures & Algorithms",
    title: "Shortest Paths (Dijkstra, Bellman-Ford) & Minimum Spanning Trees (Kruskal, Prim)",
    readTime: "12 min read",
    prerequisites: ["Graph Representation, BFS, DFS & Topological Sort"],
    overview: "Finding minimum-cost network paths and tree backbones underpins internet routing and circuit design. Dijkstra solves non-negative edge paths; Bellman-Ford handles negative weights; Kruskal and Prim compute MSTs.",
    keyConcepts: [
      {
        heading: "Dijkstra vs Bellman-Ford Algorithms",
        body: "• Dijkstra: Greedy algorithm using Min-Heap priority queue. Running time: O((V + E) log V). FAILS if any edge weight is negative!\n• Bellman-Ford: Dynamic programming relaxing all E edges V - 1 times. Running time: O(V * E). Detects Negative Weight Cycles (if a distance relaxes on the V-th pass, a negative cycle exists)."
      },
      {
        heading: "Minimum Spanning Tree (MST): Kruskal vs Prim",
        body: "• Kruskal's Algorithm: Sorts edges by weight O(E log E) and adds to MST if endpoints are in disjoint sets using Disjoint Set Union (DSU with Union-By-Rank and Path Compression in near O(1) time).\n• Prim's Algorithm: Grows single tree from arbitrary root using Priority Queue in O(E log V) time. Optimal for dense graphs."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Dijkstra's Shortest Path Algorithm with Priority Queue",
      code: `import heapq

def dijkstra(graph, start_node):
    """
    graph: dict mapping node to list of (neighbor, weight)
    Returns shortest distance dict from start_node
    """
    distances = {node: float('inf') for node in graph}
    distances[start_node] = 0
    pq = [(0, start_node)]

    while pq:
        curr_dist, u = heapq.heappop(pq)
        if curr_dist > distances[u]:
            continue

        for v, weight in graph[u]:
            dist = curr_dist + weight
            if dist < distances[v]:
                distances[v] = dist
                heapq.heappush(pq, (dist, v))

    return distances`
    },
    takeaways: [
      "Disjoint Set Union (DSU): Path compression flattens tree structure, achieving inverse Ackermann complexity α(N) <= 4.",
      "A Minimum Spanning Tree has exactly V - 1 edges and no cycles.",
      "Floyd-Warshall Algorithm computes All-Pairs Shortest Paths in O(V^3) time via dynamic programming."
    ],
    externalLinks: [
      { label: "MIT 6.006: Dijkstra's Algorithm", url: "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/" },
      { label: "CLRS Chapter 24: Single-Source Shortest Paths", url: "https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/" }
    ]
  },

  "Dynamic Programming: Memoization, Tabulation & Optimal Substructure": {
    subject: "Data Structures & Algorithms",
    title: "Dynamic Programming: Overlapping Subproblems, Memoization & Tabulation",
    readTime: "12 min read",
    prerequisites: ["Asymptotic Notations (Big-O, Omega, Theta) & Master Theorem"],
    overview: "Dynamic Programming solves complex problems by breaking them into simpler subproblems, solving each subproblem once, and persisting results to eliminate exponential redundant computation.",
    keyConcepts: [
      {
        heading: "Two Essential Hallmarks of DP",
        body: "1. Optimal Substructure: An optimal solution to the overall problem incorporates optimal solutions to its constituent subproblems.\n2. Overlapping Subproblems: The recursive problem space repeatedly visits identical subproblems (e.g. naive Fibonacci computes fib(3) thousands of times)."
      },
      {
        heading: "Top-Down (Memoization) vs Bottom-Up (Tabulation)",
        body: "• Top-Down (Memoization): Natural recursion augmented with a lookup cache (hash map / array). Computes only subproblems strictly required along execution path, but incurs recursion call-stack overhead.\n• Bottom-Up (Tabulation): Iterative table filling starting from base cases up to target state. Eliminates recursion stack limits and enables space-optimization (e.g. tracking only previous 2 variables)."
      }
    ],
    codeExample: {
      lang: "python",
      title: "0/1 Knapsack Problem: Space-Optimized Tabulation (O(N*W) Time, O(W) Space)",
      code: `def knapsack_01(weights, values, capacity):
    """
    Solves 0/1 Knapsack where each item can be chosen at most once.
    """
    dp = [0] * (capacity + 1)

    for w_i, v_i in zip(weights, values):
        # Traverse backward to prevent using same item multiple times
        for w in range(capacity, w_i - 1, -1):
            dp[w] = max(dp[w], dp[w - w_i] + v_i)

    return dp[capacity]`
    },
    takeaways: [
      "State Compression: If DP state at step i depends only on step i - 1, auxiliary space can be reduced by a full dimension (e.g. O(N*W) -> O(W)).",
      "Longest Common Subsequence (LCS): Underpins Git diff and bioinformatics sequence alignment.",
      "NP-Completeness: 0/1 Knapsack is NP-Complete; DP runs in pseudo-polynomial time O(N * W)."
    ],
    externalLinks: [
      { label: "MIT 6.006: Dynamic Programming Lectures", url: "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/" },
      { label: "GeeksforGeeks: Dynamic Programming Algorithms", url: "https://www.geeksforgeeks.org/dynamic-programming/" }
    ]
  },

  // ==========================================================================
  // DISCIPLINE 5: SYSTEM DESIGN & DISTRIBUTED SYSTEMS
  // ==========================================================================
  "Vertical vs Horizontal Scaling & Load Balancing Techniques": {
    subject: "System Design & Distributed Systems",
    title: "Vertical vs Horizontal Scaling, Reverse Proxies & Load Balancing Algorithms",
    readTime: "10 min read",
    prerequisites: ["Computer Networks Basics"],
    overview: "Scaling expands application capacity to service rising user traffic. Vertical scaling augments single-machine hardware, while horizontal scaling distributes stateless workloads across clusters arbitrated by load balancers.",
    keyConcepts: [
      {
        heading: "Vertical Scaling (Scale-Up) vs Horizontal Scaling (Scale-Out)",
        body: "• Vertical Scaling: Adding more CPU cores, RAM, and SSD throughput to single host. Zero architectural changes required, but bounded by physical hardware ceilings and single-point-of-failure (SPOF).\n• Horizontal Scaling: Adding commodity servers behind a reverse proxy. Infinite headroom and fault resilience, but requires stateless application architecture and distributed caching."
      },
      {
        heading: "Load Balancing Algorithms",
        body: "• Round Robin: Distributes requests sequentially across active server pool.\n• Weighted Round Robin: Adjusts allocation according to server compute capacity.\n• Least Connections: Directs incoming connection to the server with fewest active connections (ideal for long-lived sessions / WebSockets).\n• IP Hash: Maps client IP address to deterministic backend server, ensuring session affinity without centralized redis cache."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Round Robin and Least-Connections Load Balancer Simulation",
      code: `class LoadBalancer:
    def __init__(self, servers):
        self.servers = servers
        self.rr_index = 0
        self.active_conns = {s: 0 for s in servers}

    def get_round_robin(self):
        server = self.servers[self.rr_index]
        self.rr_index = (self.rr_index + 1) % len(self.servers)
        return server

    def get_least_connections(self):
        # Select server with minimal active TCP sockets
        return min(self.servers, key=lambda s: self.active_conns[s])`
    },
    takeaways: [
      "Layer 4 (L4) vs Layer 7 (L7) Load Balancing: L4 routes at TCP/UDP level without inspecting HTTP headers; L7 inspects URL path, cookies, and HTTP headers for intelligent routing.",
      "Health Checks: Active heartbeat probes (e.g. GET /health) drop unhealthy nodes from upstream pool automatically.",
      "Stateless Application Tier: Store user sessions in Redis or encrypted JWTs to allow any backend node to service any request."
    ],
    externalLinks: [
      { label: "Nginx Load Balancing Guide", url: "https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/" },
      { label: "AWS Elastic Load Balancing Architecture", url: "https://aws.amazon.com/elasticloadbalancing/" }
    ]
  },

  "Consistent Hashing & Distributed Caching (Redis/Memcached)": {
    subject: "System Design & Distributed Systems",
    title: "Consistent Hashing Ring, Virtual Nodes & Distributed Caching",
    readTime: "11 min read",
    prerequisites: ["Vertical vs Horizontal Scaling & Load Balancing Techniques"],
    overview: "Distributed caches reduce database query load and latency. When cluster nodes are added or removed, standard hash modulo (key % N) invalidates nearly 100% of cached keys. Consistent Hashing limits remapping to only K/N keys.",
    keyConcepts: [
      {
        heading: "The Consistent Hashing Ring & Virtual Nodes",
        body: "• Hash Ring: The hash space wraps around in a circular ring [0, 2^32 - 1].\n• Key Placement: Both cache servers and data keys are mapped onto the ring using MD5/MurmurHash. A key is stored on the first server encountered moving clockwise.\n• Virtual Nodes (Vnodes): Mapping multiple virtual tokens per physical node spreads data evenly across the ring, preventing non-uniform hotspots and cascading overload when a server fails."
      },
      {
        heading: "Caching Strategies",
        body: "• Cache-Aside (Lazy Loading): Application queries cache; on miss, queries DB, populates cache, returns. Resilient to cache crashes, but initial reads suffer cache-miss penalty.\n• Write-Through: Application writes to cache, which synchronously writes to DB before confirming. High consistency, higher write latency.\n• Write-Back (Write-Behind): Application writes to cache; cache asynchronously writes to DB in batches. Extreme write speed, small data-loss window on crash."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Consistent Hashing Ring with Virtual Nodes in Python",
      code: `import bisect
import hashlib

class ConsistentHashRing:
    def __init__(self, nodes=None, num_vnodes=100):
        self.num_vnodes = num_vnodes
        self.ring = []
        self.vnode_map = {}
        for node in (nodes or []):
            self.add_node(node)

    def _hash(self, key):
        return int(hashlib.md5(key.encode()).hexdigest(), 16)

    def add_node(self, node):
        for i in range(self.num_vnodes):
            vnode_key = f"{node}#vnode{i}"
            h = self._hash(vnode_key)
            bisect.insort(self.ring, h)
            self.vnode_map[h] = node

    def get_node(self, data_key):
        if not self.ring:
            return None
        h = self._hash(data_key)
        idx = bisect.bisect_right(self.ring, h) % len(self.ring)
        return self.vnode_map[self.ring[idx]]`
    },
    takeaways: [
      "Cache Stampede (Thundering Herd): Thousands of concurrent requests hit the DB simultaneously when a popular key expires. Mitigated via Mutex Locking or Probabilistic Early Expiration (XFetch).",
      "Cache Penetration: Requests for non-existent keys bypass cache and hammer DB. Mitigated via Bloom Filters.",
      "Redis vs Memcached: Redis is single-threaded event-loop supporting rich data structures (Lists, Sets, Hashes, PubSub) with disk persistence (RDB/AOF); Memcached is multi-threaded pure in-memory key-value."
    ],
    externalLinks: [
      { label: "Dynamo: Amazon's Highly Available Key-Value Store", url: "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf" },
      { label: "Redis Official Documentation: Caching Patterns", url: "https://redis.io/docs/manual/client-side-caching/" }
    ]
  },

  "Database Sharding, Replication Strategies & Read Replicas": {
    subject: "System Design & Distributed Systems",
    title: "Database Horizontal Partitioning (Sharding) & Primary-Replica Replication",
    readTime: "11 min read",
    prerequisites: ["ACID Properties & Transaction Schedules (Serializability)"],
    overview: "When data volumes exceed single-server storage or write throughput, databases must be horizontally sharded across multiple physical nodes with asynchronous or synchronous read replicas.",
    keyConcepts: [
      {
        heading: "Replication Patterns & Replication Lag",
        body: "• Primary-Replica (Active-Passive): All writes hit single Primary; changes stream to Read Replicas via Write-Ahead Log (WAL) replication. Excellent for read-heavy workloads (e.g. 95% reads).\n• Replication Lag: Asynchronous replication introduces a temporal window where replicas serve stale data (Eventual Consistency).\n• Read-Your-Own-Writes Guarantee: Direct reads to Primary immediately after a user write for that user's subsequent page render."
      },
      {
        heading: "Database Sharding Architectures",
        body: "• Range-Based Sharding: Partition by range (e.g. User IDs 1-1M -> Shard 1). Can lead to write hotspots on newest IDs.\n• Hash-Based Sharding: Hash(Shard_Key) % Num_Shards. Uniform distribution, but expensive to rebalance without consistent hashing.\n• Sharding Challenges: Cross-shard distributed joins are extremely expensive; multi-shard transactions require Two-Phase Commit (2PC)."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Hash-Based Shard Router Implementation",
      code: `import zlib

class ShardRouter:
    def __init__(self, shards):
        # shards: list of connection pool instances ['db_shard_0', 'db_shard_1', ...]
        self.shards = shards

    def get_shard_connection(self, user_id):
        # CRC32 hash for uniform dispersion
        shard_idx = zlib.crc32(str(user_id).encode()) % len(self.shards)
        return self.shards[shard_idx]`
    },
    takeaways: [
      "Select Shard Key with high cardinality and even query distribution (e.g. user_id or tenant_id).",
      "Two-Phase Commit (2PC): Coordinator asks all shards 'Prepare?'; if all vote YES, sends 'Commit!'. Slow and blocks if coordinator crashes.",
      "Split-Brain Scenario: Network partition causes two replicas to believe each is Primary. Prevented via Quorum Consensus."
    ],
    externalLinks: [
      { label: "Martin Kleppmann: Designing Data-Intensive Applications", url: "https://dataintensive.net/" },
      { label: "Vitess: Horizontal Scaling for MySQL at Planet Scale", url: "https://vitess.io/" }
    ]
  },

  "CAP Theorem & PACELC Trade-Offs in Distributed Systems": {
    subject: "System Design & Distributed Systems",
    title: "The CAP Theorem, PACELC Extension & Consistency Models",
    readTime: "10 min read",
    prerequisites: ["Database Sharding, Replication Strategies & Read Replicas"],
    overview: "Network partitions are unavoidable in distributed systems. The CAP theorem proves that a distributed data store can guarantee at most two of: Consistency, Availability, and Partition Tolerance.",
    keyConcepts: [
      {
        heading: "CAP Theorem Breakdown (Eric Brewer)",
        body: "• Consistency (Linearizability): Every read receives the most recent write or an error.\n• Availability: Every non-failing node returns a non-error response, without guarantee it contains the latest write.\n• Partition Tolerance (P): System continues operating despite arbitrary packet loss or network split.\n• The Trade-off: Because physical networks WILL experience partitions (cables cut, switch failure), systems must choose between CP (Consistency over Availability, e.g. HBase, Raft) or AP (Availability over Consistency, e.g. Cassandra, DynamoDB)."
      },
      {
        heading: "PACELC Theorem (Daniel Abadi)",
        body: "CAP describes behavior only during rare network partitions. PACELC states:\nIf Partition (P), trade off Availability (A) and Consistency (C);\nELSE (E), trade off Latency (L) and Consistency (C).\n• Example: MongoDB is PC/EC (prefers consistency); Cassandra is PA/EL (prefers availability and low latency)."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Quorum Read and Write Consensus Invariant (R + W > N)",
      code: `def verify_strong_consistency_quorum(replication_factor, read_quorum, write_quorum):
    """
    Verifies if Quorum configuration guarantees Strong Consistency (Linearizability).
    Must satisfy: Read_Quorum + Write_Quorum > Replication_Factor (R + W > N)
    """
    has_overlap = (read_quorum + write_quorum) > replication_factor
    return {
        "strong_consistency": has_overlap,
        "overlap_nodes": (read_quorum + write_quorum) - replication_factor,
        "recommendation": "Guaranteed read overlap" if has_overlap else "Eventual consistency only"
    }

# Standard 3-node cluster: N=3, W=2, R=2 => 2 + 2 = 4 > 3 (Strongly Consistent!)`
    },
    takeaways: [
      "BASE Philosophy (AP Systems): Basically Available, Soft state, Eventual consistency.",
      "Eventual Consistency: If no new updates are made, all replicas will eventually converge to identical values.",
      "Vector Clocks: Data structure for detecting concurrent conflicting writes in masterless distributed systems without synchronized wall-clock times."
    ],
    externalLinks: [
      { label: "Eric Brewer: CAP Twelve Years Later - How the Rules Have Changed", url: "https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/" },
      { label: "Daniel Abadi: Consistency Tradeoffs in Modern Distributed Database System Design", url: "https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf" }
    ]
  },

  "Asynchronous Message Queues & Event Streaming (Kafka/RabbitMQ)": {
    subject: "System Design & Distributed Systems",
    title: "Asynchronous Message Queues, AMQP (RabbitMQ) vs Distributed Log Streaming (Kafka)",
    readTime: "11 min read",
    prerequisites: ["Vertical vs Horizontal Scaling & Load Balancing Techniques"],
    overview: "Message brokers decouple microservices, absorb bursty write spikes, and enable asynchronous event-driven architectures. RabbitMQ implements smart-broker message routing; Kafka implements a distributed, durable append-only commit log.",
    keyConcepts: [
      {
        heading: "RabbitMQ (AMQP) vs Apache Kafka Paradigm",
        body: "• RabbitMQ: Smart broker, dumb consumer. Messages pushed to queues via exchanges (Direct, Fanout, Topic). Messages deleted immediately once acknowledged by a consumer.\n• Apache Kafka: Dumb broker, smart consumer. Persistent append-only partitioned commit log on disk. Consumers pull records and track their own read progress via an offset pointer. Messages retained on disk for days/weeks, allowing multiple independent consumer groups to replay history."
      },
      {
        heading: "Delivery Guarantees & Idempotency",
        body: "• At-most-once: Messages may be lost, never redelivered (ACK before processing).\n• At-least-once: Messages never lost, but may be redelivered on network failure. Requires Idempotent Consumers!\n• Exactly-once: Achieved via transactional outbox patterns, idempotent keys, or Kafka transactional APIs."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Idempotent Consumer Pattern with Redis Deduplication",
      code: `import redis

r = redis.Redis(host='localhost', port=6379, db=0)

def process_event_idempotent(event_id, payload):
    """
    Ensures message is processed exactly once even if redelivered by broker.
    """
    # Atomic SETNX (Set if Not eXists) with 24-hour TTL
    is_new = r.set(f"processed_event:{event_id}", "1", nx=True, ex=86400)
    if not is_new:
        print(f"Duplicate event {event_id} skipped!")
        return {"status": "SKIPPED_DUPLICATE"}

    # Execute business operation
    print(f"Processing event {event_id}: {payload}")
    return {"status": "SUCCESS"}`
    },
    takeaways: [
      "Backpressure: Prevents fast producers from suffocating consumer memory; consumers pull batches at their own processing rate.",
      "Dead Letter Queue (DLQ): Poison-pill messages that fail repeatedly after N retries are redirected to a DLQ for manual inspection.",
      "Partitioning in Kafka: Keys with identical hash map to identical partition, preserving strict message ordering per entity (e.g. all transactions for user_123)."
    ],
    externalLinks: [
      { label: "Kafka Documentation: Design and Architectural Principles", url: "https://kafka.apache.org/documentation/#design" },
      { label: "RabbitMQ Tutorials and AMQP Specifications", url: "https://www.rabbitmq.com/tutorials" }
    ]
  },

  "Distributed Consensus (Raft, Paxos) & Leader Election": {
    subject: "System Design & Distributed Systems",
    title: "Distributed Consensus: The Raft Consensus Algorithm & Leader Election",
    readTime: "12 min read",
    prerequisites: ["CAP Theorem & PACELC Trade-Offs in Distributed Systems"],
    overview: "Consensus algorithms allow a collection of machines to maintain an agreed, replicated state machine despite machine crashes and network partitions. Raft decomposes consensus into Leader Election, Log Replication, and Safety.",
    keyConcepts: [
      {
        heading: "Raft Node Roles & Term Numbers",
        body: "• Follower: Passive; responds to incoming RPCs from leaders and candidates. If heartbeat election timer expires without contact, transitions to Candidate.\n• Candidate: Increments current term, votes for itself, and broadcasts RequestVote RPC to all peers.\n• Leader: Elected if receiving votes from a majority (Quorum = N/2 + 1). Sends periodic empty AppendEntries RPCs (heartbeats) to suppress elections."
      },
      {
        heading: "Log Replication & The Safety Property",
        body: "• Leader appends incoming client commands to its local log and sends AppendEntries RPC to followers.\n• Entry Committed: Once replicated across a majority of nodes, leader applies entry to state machine and returns result to client.\n• Leader Completeness: If a log entry is committed in a given term, that entry will be present in the logs of leaders for all higher terms (guaranteed because voters reject candidates whose log is less up-to-date than their own)."
      }
    ],
    codeExample: {
      lang: "python",
      title: "Raft Randomized Election Timer Simulation",
      code: `import random
import time

class RaftNode:
    def __init__(self, node_id, peers):
        self.node_id = node_id
        self.peers = peers
        self.state = "FOLLOWER"
        self.current_term = 0
        self.voted_for = None
        self.reset_election_timeout()

    def reset_election_timeout(self):
        # Randomized timer between 150ms and 300ms prevents split-vote ties
        self.timeout = random.uniform(0.150, 0.300)
        self.last_heartbeat = time.time()

    def check_heartbeat(self):
        if self.state != "LEADER" and (time.time() - self.last_heartbeat) > self.timeout:
            self.start_election()

    def start_election(self):
        self.state = "CANDIDATE"
        self.current_term += 1
        self.voted_for = self.node_id
        self.reset_election_timeout()
        print(f"Node {self.node_id} initiated election for Term {self.current_term}")`
    },
    takeaways: [
      "Randomized Election Timeouts (150ms - 300ms) prevent simultaneous candidate transitions, ensuring split-vote ties are resolved rapidly in the subsequent term.",
      "Byzantine Fault Tolerance: Raft and Paxos assume fail-stop crash faults, not malicious/tampered nodes (which require PBFT).",
      "Production Systems: etcd (Kubernetes coordination engine) and Consul utilize Raft for distributed key-value state consensus."
    ],
    externalLinks: [
      { label: "The Secret Lives of Data: Raft Visualization", url: "https://thesecretlivesofdata.com/raft/" },
      { label: "Ongaro & Ousterhout: In Search of an Understandable Consensus Algorithm (Raft)", url: "https://raft.github.io/raft.pdf" }
    ]
  }
};

// Generates a comprehensive fallback study guide for any topic in the curriculum
export function getStudyNotesForTopic(topicName, subjectName = "Core Engineering") {
  if (!topicName) {
    return CURATED_TOPIC_NOTES["OS Architecture & Dual Mode Operations"];
  }

  // 1. Direct exact key match
  if (CURATED_TOPIC_NOTES[topicName]) {
    return CURATED_TOPIC_NOTES[topicName];
  }

  // 2. Case-insensitive exact match
  const lowerName = topicName.toLowerCase().trim();
  for (const [key, notes] of Object.entries(CURATED_TOPIC_NOTES)) {
    if (key.toLowerCase().trim() === lowerName) {
      return notes;
    }
  }

  // 3. Normalized keyword substring match
  for (const [key, notes] of Object.entries(CURATED_TOPIC_NOTES)) {
    const keyLower = key.toLowerCase();
    if (keyLower.includes(lowerName) || lowerName.includes(keyLower)) {
      return notes;
    }
    // Check significant word intersections
    const keyWords = keyLower.split(/[\s,()&-]+/).filter(w => w.length > 3);
    const queryWords = lowerName.split(/[\s,()&-]+/).filter(w => w.length > 3);
    const commonWords = keyWords.filter(w => queryWords.includes(w));
    if (commonWords.length >= 2) {
      return notes;
    }
  }

  // 4. High-yield structured dynamic syllabus note
  return {
    subject: subjectName,
    title: topicName,
    readTime: "9 min read",
    prerequisites: ["Curriculum Foundations & Core Systems Architecture"],
    overview: `${topicName} is a core foundational pillar of modern computer science and software engineering. Mastering this concept provides essential proficiency in systems-level architecture, computational efficiency, invariant preservation, and reliable real-world implementation.`,
    keyConcepts: [
      {
        heading: "1. Theoretical Mechanics & Invariants",
        body: `• Invariant Maintenance: System state guarantees and constraints that must remain true across all operations.\n• Architectural Boundaries: Clear separation of responsibility to ensure modularity, high cohesion, and loose coupling.\n• Operational Trade-offs: Calibrating space complexity, execution time, disk I/O, and CPU cycle utilization.`
      },
      {
        heading: "2. Engineering Implementation & Edge Cases",
        body: `• Concurrency & State Safety: Preventing race conditions, resource starvation, and memory leaks in multithreaded systems.\n• Error Handling & Fault Isolation: Establishing clear transaction boundaries and telemetry logging to detect anomalies early.`
      }
    ],
    codeExample: {
      lang: "python",
      title: `Production Engineering Pattern for ${topicName}`,
      code: `# Production-grade architectural template for ${topicName}
class SystemNode:
    def __init__(self, node_id: str, capacity: int = 100):
        self.node_id = node_id
        self.capacity = capacity
        self.state = "INITIALIZED"

    def execute_transaction(self, payload: dict) -> dict:
        """Executes operation while strictly verifying safety invariants."""
        if not payload:
            raise ValueError("Payload cannot be empty")
        self.state = "PROCESSING"
        # Core algorithmic execution logic
        return {"status": "SUCCESS", "node_id": self.node_id, "items_processed": len(payload)}`
    },
    takeaways: [
      `Analyze best-case, average-case, and worst-case performance bounds for ${topicName}.`,
      "Consider concurrency, fault isolation, and data consistency under distributed network partitions.",
      "Review prerequisite topics before advancing to advanced system architectures."
    ],
    externalLinks: [
      { label: `GeeksforGeeks: ${topicName}`, url: `https://www.geeksforgeeks.org/search/?q=${encodeURIComponent(topicName)}` },
      { label: "NPTEL Computer Science Curricula", url: "https://nptel.ac.in/courses" }
    ]
  };
}
