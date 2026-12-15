import os
import pathlib
import sys
from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from google.adk.tools.skill_toolset import SkillToolset
from mcp import StdioServerParameters
from google.genai import types
from .save_raw_listing import save_raw_listings 

scrapling_skill = load_skill_from_dir(
    pathlib.Path(__file__).resolve().parent / ".agents" / "skills" / "scrapling-official"
)

scripts_dir = pathlib.Path(sys.executable).resolve().parent
mcp_bin = scripts_dir / ("scrapling-mcp.exe" if os.name == "nt" else "scrapling-mcp")

scrapling_mcp = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=str(mcp_bin),
            args=[],
        ),
        timeout=60.0,
    )
)

root_agent = Agent(
    model='gemini-3.5-flash-lite',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction=(
        'Answer user questions to the best of your knowledge. '
        'Load and follow the scrapling-official skill when working with web scraping or Scrapling, '
        'and use the Scrapling MCP tools to fetch pages.'
    ),
    generate_content_config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_level="LOW"
            )
        ),
   
    tools=[SkillToolset(skills=[scrapling_skill]), scrapling_mcp,save_raw_listings],
)
 