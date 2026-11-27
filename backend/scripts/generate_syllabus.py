import os
import sys
import json
import argparse
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

DEFAULT_OS_SYLLABUS_TEXT = """
B.Tech CSE - Operating Systems Syllabus
Unit 1: Introduction to Operating Systems
- Operating System Functions, Types and Architecture
- System Calls and OS Operations
- Dual Mode Operation and Kernel vs User Space

Unit 2: Process Management
- Process Concept, States and Process Control Block (PCB)
- Process Scheduling and Schedulers (Long, Short, Medium term)
- Inter-Process Communication (IPC) Mechanisms

Unit 3: CPU Scheduling
- CPU Scheduling Concepts and Criteria
- Non-Preemptive Scheduling (FCFS, SJF)
- Preemptive Scheduling (Round Robin, Priority, Multilevel Queue)

Unit 4: Process Synchronization
- Critical Section Problem and Race Conditions
- Peterson's Solution and Hardware Synchronization
- Semaphores and Classic Synchronization Problems

Unit 5: Deadlocks & Memory Management
- Deadlock Characterization and Handling (Prevention, Avoidance - Banker's Algorithm)
- Memory Management: Contiguous Allocation and Paging
- Virtual Memory and Demand Paging
"""

SYSTEM_PROMPT = """You are a senior computer science curriculum architect.
Your job is to parse a university syllabus text and convert it into a strictly formatted JSON topic tree with prerequisite dependencies.

Requirements:
1. Extract the Subject name, a brief description, and all Units.
2. For each Unit, extract individual granular topics.
3. For each topic:
   - "name": Concise topic name
   - "order_index": Sequential 1-based integer ordering across the whole curriculum
   - "prerequisite_topic_name": The exact name of an earlier topic that MUST be learned before this one (or null if none)
4. Order topics logically so prerequisites are always introduced earlier in order_index.
5. Return ONLY a valid JSON object matching this schema, without markdown formatting or code blocks:
{
  "subject": "Subject Name",
  "description": "Brief subject description",
  "units": [
    {
      "unit": "Unit 1: Name",
      "topics": [
        {
          "name": "Topic Name",
          "order_index": 1,
          "prerequisite_topic_name": null
        }
      ]
    }
  ]
}
"""

def generate_syllabus_json(raw_text: str, output_path: str):
    llm = get_llm(temperature=0.1)
    print(f"Generating structured syllabus JSON using {llm.__class__.__name__}...")
    
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Here is the syllabus text to parse:\n\n{raw_text}")
    ]
    
    response = llm.invoke(messages)
    content = response.content
    
    # If returned as a list of dicts (Gemini multi-part), combine text
    if isinstance(content, list):
        content = "".join([part.get("text", "") if isinstance(part, dict) else str(part) for part in content])
    
    # Strip markdown code fences if LLM included them
    content = content.strip()
    if content.startswith("```json"):
        content = content[7:]
    elif content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    try:
        parsed_json = json.loads(content)
    except json.JSONDecodeError as e:
        print(f"Error parsing LLM response as JSON: {e}")
        print("Raw response:\n", content)
        sys.exit(1)

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(parsed_json, f, indent=2)

    print(f"Successfully generated structured syllabus JSON at: {output_file.resolve()}")
    print(f"Subject: {parsed_json.get('subject')}")
    print(f"Total Units: {len(parsed_json.get('units', []))}")
    total_topics = sum(len(u.get("topics", [])) for u in parsed_json.get("units", []))
    print(f"Total Topics: {total_topics}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate structured syllabus JSON from syllabus text")
    parser.add_argument("--input", type=str, help="Path to syllabus text file (optional, defaults to B.Tech OS syllabus)")
    parser.add_argument("--output", type=str, default="../../data/syllabus_os.json", help="Path to output JSON file")
    args = parser.parse_args()

    if args.input and os.path.exists(args.input):
        with open(args.input, "r", encoding="utf-8") as f:
            raw_text = f.read()
    else:
        raw_text = DEFAULT_OS_SYLLABUS_TEXT

    generate_syllabus_json(raw_text, args.output)
