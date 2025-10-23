from crewai.tools import BaseTool
from dotenv import load_dotenv
import os
# from agents.text_to_video_agent import TextToVideoTool

# Load environment variables
load_dotenv()

# Create a simple tool that doesn't require external dependencies
class SimpleSearchTool(BaseTool):
    name: str = "Information Search"
    description: str = "A tool to search for information on any topic"
    
    def _run(self, query: str) -> str:
        return f"Searching for: {query}"

# Create an instance of the tool
search_tool = SimpleSearchTool()

print("Simple search tool initialized")



# Initialize the tool
# video_tool = TextToVideoTool()