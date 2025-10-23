# This file makes the agents directory a Python package
# Define all exports but don't import anything yet to avoid circular imports
__all__ = [
    'blog_researcher',
    'blog_writer',
    'voice_agent',
    'video_agent',
    'generate_blog',
    'research_task',
    'write_task',
    'speech_task',
    'video_task',
    'search_tool',
    'TextToSpeechTool'
]

# Lazy imports to avoid circular dependencies
_imports = {}

def __getattr__(name):
    if name in _imports:
        return _imports[name]
        
    if name == 'blog_researcher' or name == 'blog_writer' or name == 'voice_agent' or name == 'text_to_speech':
        from .agents import blog_researcher, blog_writer, voice_agent, text_to_speech
        _imports['blog_researcher'] = blog_researcher
        _imports['blog_writer'] = blog_writer
        _imports['voice_agent'] = voice_agent
        _imports['text_to_speech'] = text_to_speech
        return _imports[name]
    elif name == 'generate_blog':
        from .crew import generate_blog
        _imports['generate_blog'] = generate_blog
        return generate_blog
    elif name == 'research_task' or name == 'write_task' or name == 'speech_task':
        from .tasks import research_task, write_task, speech_task
        _imports['research_task'] = research_task
        _imports['write_task'] = write_task
        _imports['speech_task'] = speech_task
        return _imports[name]
    elif name == 'search_tool':
        from .tools import search_tool
        _imports['search_tool'] = search_tool
        return search_tool
    elif name == 'video_agent' or name == 'video_task':
        from .agents import video_agent
        from .tasks import video_task
        _imports['video_agent'] = video_agent
        _imports['video_task'] = video_task
        return _imports[name]

        
    raise AttributeError(f"module 'agents' has no attribute '{name}'")
