from crewai import Agent
from crewai.tools import BaseTool
from .tools import search_tool
from dotenv import load_dotenv
import os

load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
os.environ["OPENAI_MODEL_NAME"] = "gpt-3.5-turbo"

# Create a basic researcher agent with the search tool
blog_researcher = Agent(
    role='AI/ML Content Expert',
    goal='Provide information about {topic} based on your existing knowledge',
    verbose=True,
    memory=True,
    tools=[search_tool],
    backstory=(
        "You are an AI assistant with knowledge about artificial intelligence, "
        "machine learning, and data science. You provide clear and accurate "
        "information based on your training data and available tools."
    )
)

# Enhanced writer agent with better instructions
blog_writer = Agent(
    role='Senior Technical Content Writer',
    goal=(
        'Create well-researched, engaging, and informative content about {topic} '
        'that provides real value to readers.'
    ),
    verbose=True,
    memory=True,
    max_iter=5,  # Allow more iterations for better content generation
    backstory=(
        "You are an experienced technical writer with expertise in creating "
        "high-quality, informative content. You have a talent for explaining "
        "complex topics in a way that's easy to understand while maintaining "
        "technical accuracy. Your writing is clear, engaging, and well-structured, "
        "with proper formatting and attention to detail."
    ),
    # Additional instructions for better content generation
    instructions=[
        "Always structure your content with clear headings and subheadings.",
        "Use bullet points and numbered lists to improve readability.",
        "Include relevant examples and use cases to illustrate key points.",
        "Ensure technical accuracy and provide sources when possible.",
        "Maintain a consistent tone and style throughout the content.",
        "Use markdown formatting for better readability (headings, lists, code blocks, etc.)."
    ]
)
class TextToSpeechTool(BaseTool):
    name: str = "Text to Speech Tool"
    description: str = "Converts text to speech and saves it as an audio file"
    
    def _run(self, text: str, output_file: str = 'output.mp3', lang: str = 'en') -> str:
        """
        Convert text to speech and save as an audio file.
        
        Args:
            text (str): The text to convert to speech
            output_file (str): Name of the output audio file
            lang (str): Language code (default: 'en' for English)
            
        Returns:
            str: Status message indicating success or failure
        """
        try:
            from gtts import gTTS
            import os
            
            # Set up paths
            backend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend')
            output_path = os.path.join(backend_dir, output_file)
            
            # Ensure output directory exists
            os.makedirs(backend_dir, exist_ok=True)
            
            # Generate speech
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(output_path)
            
            return f"Audio file successfully saved to {output_path}"
        except Exception as e:
            return f"Error generating speech: {str(e)}"

# Voice Agent
voice_agent = Agent(
    role='Voice Over Artist',
    goal='Convert text content into natural-sounding speech',
    verbose=True,
    backstory=(
        "You are an expert at converting written content into natural-sounding speech. "
        "You ensure the tone and pacing match the content's intent and audience."
    )
)

# Video Agent
video_agent = Agent(
    role='Video Producer',
    goal='Create engaging video content from text and audio',
    verbose=True,
    tools=[TextToSpeechTool()],  # Add the text-to-speech tool
    backstory=(
        "You are a skilled video producer who can create engaging video content "
        "by combining text, images, and audio in a compelling way. "
        "You use various tools to generate speech and combine it with visual elements."
    )
)
