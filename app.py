# 1. Imports
import os
from smolagents import ToolCallingAgent, DuckDuckGoSearchTool, OpenAIServerModel, tool, GradioUI
from tools.final_answer import FinalAnswerTool
from pypdf import PdfReader

# 2. Model Setup
model = OpenAIServerModel(
   model_id="gpt-4o-mini",
)

# 3. Knowledge Base Retrieval Tools
@tool
def get_information(query: str) -> str:
    """ALWAYS use this tool to answer ANY question about AI consulting services, pricing, offerings, or company information. Never answer from memory.
    Args:
        query: The question to look up in the knowledge base
    """
    try:
        kb_folder = "knowledge_base"

        if not os.path.exists(kb_folder):
            return "Knowledge base folder not found."

        pdf_files = [f for f in os.listdir(kb_folder) if f.endswith(".pdf")]

        if not pdf_files:
            return "No documents found in the knowledge base."

        all_chunks = []
        for pdf_file in pdf_files:
            pdf_path = os.path.join(kb_folder, pdf_file)
            reader = PdfReader(pdf_path)
            for page in reader.pages:
                text = page.extract_text()
                if text.strip():
                    all_chunks.append(text.strip())

        if not all_chunks:
            return "Could not extract text from documents."

        query_words = query.lower().split()
        stop_words = {'what', 'is', 'the', 'a', 'an', 'and', 'or', 'for', 'are', 'your', 'how', 'much', 'does', 'do', 'you', 'latest'}
        query_words = [w for w in query_words if w not in stop_words]
        scored_chunks = []

        for chunk in all_chunks:
            chunk_lower = chunk.lower()
            score = sum(1 for word in query_words if word in chunk_lower)
            if score > 0:
                scored_chunks.append((score, chunk))

        scored_chunks.sort(reverse=True, key=lambda x: x[0])

        if not scored_chunks:
            return "No relevant information found in the knowledge base for this query."

        top_chunks = [chunk for _, chunk in scored_chunks[:2]]
        return "\nRelevant information found:\n\n" + "\n\n---\n\n".join(top_chunks)

    except Exception as e:
        return f"Error searching knowledge base: {str(e)}"
    
# 4. Sub Agents
final_answer = FinalAnswerTool()

# Web Agent - Searches the internet
web_agent = ToolCallingAgent(
    model=model,
    tools=[final_answer, DuckDuckGoSearchTool()],
    name="web_agent",
    description="ALWAYS use DuckDuckGoSearchTool to search before answering. NEVER answer from memory or training data. Only use this for current external information not in company documents.",
    max_steps=5,
    verbosity_level=1,
)

# RAG Agent - searches internal knowledge database
rag_agent = ToolCallingAgent(
    model=model,
    tools=[final_answer, get_information],
    name="rag_agent",
    description="ALWAYS use this agent FIRST for any question about the firm's services, pricing, target industries, technology stack, retainer plans, or company information. This agent searches the official knowledge base PDF.",
    max_steps=5,
    verbosity_level=1,
)

# 5. Manager Agent
manager_agent = ToolCallingAgent(
    model=model,
    tools=[final_answer],
    managed_agents=[web_agent, rag_agent],
    max_steps=10,
    verbosity_level=1,
)

# 6. Launch Agent
GradioUI(manager_agent).launch()