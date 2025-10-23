import asyncio
import threading
from crewai import Crew, Process, Task
from .agents import blog_researcher, blog_writer, voice_agent, video_agent
import tempfile

# Import tasks individually to avoid circular imports
from .tasks import research_task, speech_task, video_task,write_task

# Check if voice and video agents are available
HAS_VOICE_VIDEO = all([voice_agent, video_agent])
if not HAS_VOICE_VIDEO:
    print("Warning: Voice or Video agent not properly initialized. Some features may be limited.")

# Create a lock to prevent multiple concurrent executions
crew_lock = threading.Lock()

# Initialize the crew with all agents and tasks
crew_agents = [blog_researcher, blog_writer]
crew_tasks = [research_task, write_task]

# Add voice and video tasks if available
if HAS_VOICE_VIDEO:
    crew_agents.extend([voice_agent, video_agent])
    # Only add one async task (video_task) and make speech_task synchronous
    if speech_task:
        speech_task.async_execution = False
    if video_task:
        video_task.async_execution = True
        crew_tasks.append(video_task)
    if speech_task:
        crew_tasks.append(speech_task)

# Initialize the crew
crew = Crew(
    agents=crew_agents,
    tasks=crew_tasks,
    process=Process.sequential,
    memory=False,
    max_rpm=100,
    share_crew=False,
    verbose=True
)

def get_agents_and_tasks():
    """Helper function to get agents and tasks to avoid circular imports"""
    agents = {
        'researcher': blog_researcher,
        'writer': blog_writer
    }
    
    tasks = {
        'research': research_task,
        'write': write_task
    }
    
    # Add voice and video components if available
    if HAS_VOICE_VIDEO:
        from .agents import voice_agent, video_agent
        agents.update({
            'voice': voice_agent,
            'video': video_agent
        })
        
        from .tasks import speech_task, video_task
        tasks.update({
            'speech': speech_task,
            'video': video_task
        })
    
    return {
        'agents': agents,
        'tasks': tasks
    }

def generate_blog(topic):
    """Generate a blog post for the given topic.
    
    Args:
        topic (str): The topic to generate a blog post about
        
    Returns:
        dict: A dictionary containing the generated content and metadata
        {
            'success': bool,
            'content': str,      # The generated blog content
            'file_path': str,    # Path to the saved markdown file
            'video_url': str,    # Optional URL to the generated video
            'status': str,       # 'success' or 'error'
            'topic': str,        # The original topic
            'generated_at': str  # ISO timestamp
        }
    """
    try:
        import os
        import datetime
        
        # Ensure we have a valid topic
        if not topic or not isinstance(topic, str) or not topic.strip():
            raise ValueError("Invalid topic provided")
        
        # Create a new crew instance for this request with all available agents and tasks
        local_agents = [blog_researcher, blog_writer]
        
        # Import Task and Crew from crewai
        from crewai import Task, Crew
        
        # Create research task
        research_task = Task(
            description=f"Research information about {topic} for a blog post",
            expected_output=f"A detailed research report about {topic} that can be used to write a blog post",
            agent=blog_researcher
        )
        
        # Create writing task that depends on research_task
        write_task = Task(
            description=(
                f"Create a well-structured and engaging blog post about {topic} "
                "using the research provided"
            ),
            expected_output=(
                f"A well-structured blog post about {topic} that includes:\n"
                "1. An engaging introduction\n"
                "2. Clear section headings\n"
                "3. Well-organized content\n"
                "4. A strong conclusion\n"
                "5. Proper formatting with markdown"
            ),
            agent=blog_writer,
            context=[research_task]  # This makes research_task a dependency
        )
        
        # Create and configure the crew
        crew = Crew(
            agents=local_agents,
            tasks=[research_task, write_task],
            process=Process.sequential,  # Ensures tasks run in order
            verbose=True
        )
        
        # Execute the crew to run all tasks in sequence
        print("[DEBUG] Starting blog generation process...")
        result = crew.kickoff({"topic": topic})
        
        if not result:
            raise ValueError("Blog content generation returned no result")
            
        # Convert result to string and clean it up
        content_str = str(result).strip()
        if not content_str:
            raise ValueError("Generated content is empty")
            
        # Save the blog content to a file
        output_file = 'blog_post.md'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content_str)
        
        # Function to handle media generation in the background
        def generate_media():
            try:
                print("[DEBUG] Starting media generation...")
                
                # Ensure we have valid content
                if not result:
                    print("[ERROR] No content available for media generation")
                    return
                    
                # Convert result to string and clean it up
                content_str = str(result).strip()
                if not content_str:
                    print("[ERROR] Empty content for media generation")
                    return
                
                # Save the content to a temporary file for the media tasks
                temp_content_file = 'temp_blog_content.txt'
                with open(temp_content_file, 'w', encoding='utf-8') as f:
                    f.write(content_str)
                
                # Get agents and tasks for media generation
                agents_tasks = get_agents_and_tasks()
                
                try:
                    # Check if video agent and task are available (audio generation removed)
                    if 'video' in agents_tasks['agents'] and 'video' in agents_tasks['tasks']:
                        print("[DEBUG] Starting video generation...")
                        video_crew = Crew(
                            agents=[agents_tasks['agents']['video']],
                            tasks=[agents_tasks['tasks']['video']],
                            process=Process.sequential,
                            memory=False,
                            verbose=True
                        )
                        
                        # Generate a unique temporary directory for this video generation
                        with tempfile.TemporaryDirectory() as temp_dir:
                            video_result = video_crew.kickoff(inputs={
                                'topic': topic,
                                'content': content_str,
                                'output_file': 'output_video.mp4',
                                'temp_dir': temp_dir  # Pass the temp directory to the video generation
                            })
                        
                        video_result = video_crew.kickoff(inputs={
                            'topic': topic,
                            'content': content_str,
                            'output_file': 'output_video.mp4'
                        })
                        print(f"[DEBUG] Video generation result: {bool(video_result)}")
                    else:

                        print("[INFO] Video agent or task not available, skipping video generation")
                    
                except Exception as e:
                    print(f"[ERROR] Error in media generation: {str(e)}")
                    import traceback
                    print(f"[ERROR] Media generation traceback: {traceback.format_exc()}")
                finally:
                    # Clean up temporary files
                    import os
                    if os.path.exists(temp_content_file):
                        try:
                            os.remove(temp_content_file)
                        except:
                            pass
                
                print("[DEBUG] Media generation completed")
                
            except Exception as e:
                print(f"[ERROR] Fatal error in media generation: {str(e)}")
                import traceback
                print(f"[ERROR] Fatal traceback: {traceback.format_exc()}")
        
        # Start media generation in the background
        import threading
        print("[DEBUG] Starting media generation in background...")
        threading.Thread(target=generate_media, daemon=True).start()
        
        print("[DEBUG] Blog generation completed successfully")
        
        # Format the response with proper metadata
        response = {
            'success': True,
            'content': content_str,
            'file_path': output_file,
            'status': 'success',
            'topic': topic,
            'generated_at': datetime.datetime.now().isoformat()
        }
        
        # Add video URL if available
        if os.path.exists('output_video.mp4'):
            response['video_url'] = '/media/output_video.mp4'
            
        return response
        
    except Exception as e:
        error_msg = f"Error in generate_blog: {str(e)}"
        print(f"[ERROR] {error_msg}")
        import traceback
        error_trace = traceback.format_exc()
        print(f"[ERROR] Full traceback: {error_trace}")
        return {
            'success': False,
            'error': error_msg,
            'traceback': error_trace,
            'status': 'error'
        }

# This block only runs when the script is executed directly (not when imported)
if __name__ == "__main__":
    print("\n" + "="*50)
    print("AI Blog Post Generator".center(50))
    print("="*50)
    topic = input("\nEnter the topic you'd like to research and write about: ")
    
    result = generate_blog(topic)
    
    print("\n" + "="*50)
    print("BLOG POST GENERATED SUCCESSFULLY!".center(50))
    print("="*50)
    print(f"\nCheck 'blog_post.md' for the generated content.")