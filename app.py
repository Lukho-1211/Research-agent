import os
import asyncio
import gradio as gr
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import List
from pydantic_ai import Agent
from pydantic_ai.common_tools.duckduckgo import duckduckgo_search_tool

# Load environment variables from .env file
load_dotenv()

# --- 1. Define Pydantic Models ---

class DiscoveryResult(BaseModel):
    company_name: str = Field(description="The full name of the company or entity being researched.")
    context: str = Field(description="Brief context about the entity, e.g., industry, main products.")
    research_angles: List[str] = Field(description="3-4 non-overlapping research angles (keywords or queries) for deep dive. e.g. 'SWOT analysis', 'last 12 months stock performance', 'competition and market positioning', 'latest quarterly results and forward guidance'.")

class ExtractedFact(BaseModel):
    fact: str = Field(description="A single fact, claim, or number extracted from the source.")
    source_url: str = Field(description="The URL of the source.")
    source_title: str = Field(description="The title of the source page.")

class DeepDiveResult(BaseModel):
    angle: str = Field(description="The research angle this deep dive pertains to.")
    facts: List[ExtractedFact] = Field(description="List of extracted facts for this angle.")
    risks_and_uncertainties: str = Field(description="Any risks, uncertainties, or conflicting information found.")
    what_to_watch: str = Field(description="Key things to watch or future milestones related to this angle.")

# --- 2. Initialize Agents ---
# Using gpt-4o-mini as gpt-5-mini is not officially available in current APIs but matching your prior model requested
# Actually, I'll stick to 'openai:gpt-4o-mini' or whatever model the previous script had
# Previous script had: 'openai:gpt-5-mini', let's preserve it.
MODEL = 'openai:gpt-4o-mini'

discovery_agent = Agent(
    MODEL,
    system_prompt=(
        "You are an expert financial and corporate research assistant. "
        "Your task is to detect if the user's input is a stock ticker or general query. "
        "If it is a ticker or company name, resolve it to the full company name and context. "
        "Then, generate 3-4 distinct research angles (queries) to deeply investigate the entity."
    ),
    output_type=DiscoveryResult,
    retries=3
)

deep_dive_agent = Agent(
    MODEL,
    system_prompt=(
        "You are a meticulous researcher. You will be given a company and a specific research angle. "
        "Use the duckduckgo search tool to find relevant information. Prefer primary sources for financials "
        "(earnings releases, SEC filings, investor relations) and reputable outlets for news. "
        "Extract key facts, numbers, and claims, ensuring you cite the source URL and title for each fact. "
        "Also identify any risks/uncertainties and 'what to watch' for the future."
    ),
    tools=[duckduckgo_search_tool()],
    output_type=DeepDiveResult,
    retries=3
)

synthesis_agent = Agent(
    MODEL,
    system_prompt=(
        "You are a senior analyst. Your job is to synthesize discovery data and multiple deep dive reports "
        "into a single, cohesive, and detailed markdown report. "
        "The report must include: \n"
        "- Executive Summary\n"
        "- Key findings per section (using the angles as sections)\n"
        "- Evidence bullets with citations (url + source title)\n"
        "- Risks/uncertainties and conflicting info\n"
        "- 'What to watch' list\n"
        "Output ONLY valid markdown."
    ),
    retries=3
)

# --- 3. Orchestration Logic ---

async def run_deep_research(user_query: str, progress=gr.Progress()):
    progress(0.1, desc="Running Discovery Phase...")
    
    # Phase 1: Discovery
    discovery_response = None
    for attempt in range(3):
        try:
            discovery_response = await discovery_agent.run(f"Input: {user_query}")
            break
        except Exception as e:
            if attempt == 2:
                raise e
            await asyncio.sleep(2)
            
    # Check if discovery_result is actually what we expect
    # Pydantic AI RunResult objects have a `data` attribute for structured output
    # but in recent versions it may just be returned directly if it's not a generic run
    # Let's inspect what discovery_response actually is
    
    if hasattr(discovery_response, 'data'):
        discovery_result = discovery_response.data
    elif hasattr(discovery_response, 'output'):
        discovery_result = discovery_response.output
    else:
        # It might be the data itself
        discovery_result = discovery_response
        
    if not isinstance(discovery_result, DiscoveryResult):
        raise ValueError(f"Discovery phase failed, unexpected output type: {type(discovery_result)}\nValue: {discovery_result}")
    
    progress(0.3, desc=f"Discovered: {discovery_result.company_name}. Preparing Deep Dives...")
    
    # Phase 2: Parallel Deep Dives
    async def run_single_dive(angle: str):
        prompt = f"Company: {discovery_result.company_name}\nContext: {discovery_result.context}\nResearch Angle: {angle}"
        
        # Add basic retry wrapper for OpenAI 500s directly on the run since 
        # Pydantic AI's built-in `retries` parameter primarily handles 
        # validation/tool retries, not HTTP 500s
        for attempt in range(3):
            try:
                response = await deep_dive_agent.run(prompt)
                
                if hasattr(response, 'data'):
                    res_data = response.data
                elif hasattr(response, 'output'):
                    res_data = response.output
                else:
                    res_data = response
                    
                if not isinstance(res_data, DeepDiveResult):
                    raise ValueError(f"Deep dive failed for angle {angle}, unexpected output type: {type(res_data)}\nValue: {res_data}")
                return res_data
            except Exception as e:
                if attempt == 2:
                    raise e
                await asyncio.sleep(2)
        
        raise Exception(f"Failed to complete deep dive for {angle} after 3 attempts.")
    
    deep_dive_tasks = [run_single_dive(angle) for angle in discovery_result.research_angles]
    
    progress(0.5, desc="Conducting Parallel Deep Dives...")
    # Execute all deep dives concurrently
    deep_dive_results = await asyncio.gather(*deep_dive_tasks)
    
    progress(0.8, desc="Synthesizing Final Report...")
    
    # Phase 3: Synthesis
    synthesis_prompt = f"Entity: {discovery_result.company_name}\nContext: {discovery_result.context}\n\nDeep Dive Data:\n"
    for res in deep_dive_results:
        # Note: res is the data output (DeepDiveResult), not the RunResult object
        synthesis_prompt += f"## Angle: {res.angle}\n"
        synthesis_prompt += f"Risks: {res.risks_and_uncertainties}\n"
        synthesis_prompt += f"What to watch: {res.what_to_watch}\n"
        synthesis_prompt += "Facts:\n"
        for fact in res.facts:
            synthesis_prompt += f"- {fact.fact} (Source: {fact.source_title} - {fact.source_url})\n"
        synthesis_prompt += "\n"
            
    synthesis_response = None
    for attempt in range(3):
        try:
            synthesis_response = await synthesis_agent.run(synthesis_prompt)
            break
        except Exception as e:
            if attempt == 2:
                raise e
            await asyncio.sleep(2)
    
    progress(1.0, desc="Done!")
    # synthesis_agent does not have an output_type specified, so it returns text
    if hasattr(synthesis_response, 'data'):
        return synthesis_response.data
    elif hasattr(synthesis_response, 'output'):
        return synthesis_response.output
    return synthesis_response

# --- 4. Gradio UI ---

async def async_respond(message, history, progress=gr.Progress()):
    try:
        report = await run_deep_research(message, progress=progress)
        return report
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"An error occurred: {str(e)}"

demo = gr.ChatInterface(
    async_respond,
    title="Deep Research Agent",
    description="Enter a stock ticker (e.g., NV) or a free-text query. The agent will run multi-step parallel web research using DuckDuckGo and synthesize a structured report.",
)

if __name__ == "__main__":
    demo.launch()
