from google.adk.agents import Agent
import pathlib
from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

scrapling_skill = load_skill_from_dir(
    pathlib.Path(__file__).resolve().parent / ".agents" / "skills" / "scrapling-official"
)
root_agent = Agent(
    model='gemini-3.8-flash',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge. Load and follow the scrapling-official skill when working with web scraping or Scrapling.',
    tools=[SkillToolset(skills=[scrapling_skill])],
)
