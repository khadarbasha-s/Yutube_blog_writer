import sys
import os
import json
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse, FileResponse, HttpResponse, HttpResponseServerError
from django.conf import settings
from pathlib import Path
import tempfile
from gtts import gTTS
import asyncio
import importlib.util
import random
from datetime import datetime

# Add the project root to the Python path
# Add the project root to the Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

# Import the crew module
try:
    # Import directly from the crew module to avoid circular imports
    from agents.crew import generate_blog

except ImportError as e:
    print(f"Error importing crew module: {e}")
    print(f"Current sys.path: {sys.path}")
    print(f"Current working directory: {os.getcwd()}")
    raise

@api_view(['POST'])
def search(request):
    try:
        topic = request.data.get('query', '').strip()
        
        if not topic:
            return Response(
                {'error': 'Query parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            print(f"Starting blog generation for topic: {topic}")
            
            # Import the module dynamically to ensure we get the latest version
            try:
                from agents.crew import generate_blog
                from agents.video_service import generate_video  # Import generate_video here
            except ImportError as e:
                return Response({
                    'error': f'Failed to import required modules: {str(e)}',
                    'status': 'error',
                    'type': 'ImportError',
                    'sys_path': sys.path
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Call the synchronous generate_blog function
            print("Calling generate_blog...")
            result = generate_blog(topic)
            print(f"Blog generation result: {result}")
            
            # Check if there was an error in blog generation
            if result is None:
                return Response({
                    'error': 'Blog generation returned None',
                    'status': 'error'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
            if isinstance(result, dict) and 'error' in result:
                return Response({
                    'error': result.get('error'),
                    'details': result.get('details', ''),
                    'status': 'error'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # If we get here, the task completed successfully
            if isinstance(result, dict) and 'content' in result:
                # Ensure the content is a string
                content = result['content'] if isinstance(result['content'], str) else str(result)
                
                # Generate video from the blog content
                video_url = None
                try:
                    # Create media directory if it doesn't exist
                    os.makedirs(os.path.join(settings.BASE_DIR, 'media', 'videos'), exist_ok=True)
                    
                    video_path = generate_video(
                        blog_content=content,
                        title=topic,
                        output_path=os.path.join(settings.BASE_DIR, 'media', 'videos')
                    )
                    if video_path and os.path.exists(video_path):
                        video_url = f'/media/videos/{os.path.basename(video_path)}'
                        print(f"Video generated successfully at: {video_url}")
                    else:
                        print("Video file was not created successfully")
                except Exception as e:
                    print(f"Error generating video: {str(e)}")

                return Response({
                    'status': 'success',
                    'topic': topic,
                    'content': content,  # Return the content directly as string
                    'video_url': video_url
                })
            
            return Response({
                'error': 'Unexpected response format from blog generation',
                'status': 'error'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        except Exception as e:
            return Response({
                'error': f'Error in blog generation: {str(e)}',
                'status': 'error'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response({
            'error': f'Unexpected error: {str(e)}',
            'status': 'error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def serve_video(request):
    """
    Serve video files from the media directory
    """
    try:
        video_path = request.GET.get('path', '')
        if not video_path:
            return Response(
                {'error': 'Video path is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        full_path = os.path.join(settings.MEDIA_ROOT, video_path)
        
        if not os.path.exists(full_path):
            return Response(
                {'error': 'Video not found'},
                status=status.HTTP_404_NOT_FOUND
            )
            
        # Get the file name from the path
        file_name = os.path.basename(full_path)
        
        # Create a file response with appropriate headers for streaming
        response = FileResponse(open(full_path, 'rb'), content_type='video/mp4')
        response['Content-Disposition'] = f'inline; filename="{file_name}"'
        response['Accept-Ranges'] = 'bytes'
        
        return response
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
def text_to_speech(request):
    try:
        text = request.data.get('text', '').strip()
        
        if not text:
            return Response(
                {'error': 'Text parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Create a temporary file that will be automatically deleted when closed
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
                temp_path = temp_file.name
            
            # Generate speech using gTTS and save to the temp file
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(temp_path)
            
            # Read the file content into memory
            with open(temp_path, 'rb') as f:
                file_content = f.read()
            
            # Check if the file has content
            if len(file_content) < 1000:  # MP3 files are typically larger
                return Response({
                    'error': 'Generated audio file is too small',
                    'size': len(file_content),
                    'status': 'error'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Create response with the file content
            response = HttpResponse(file_content, content_type='audio/mpeg')
            response['Content-Disposition'] = 'attachment; filename="explanation.mp3"'
            return response
            
        except Exception as e:
            return Response({
                'error': f'Error generating speech: {str(e)}',
                'status': 'error'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        finally:
            # Make sure to clean up the temporary file
            try:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            except:
                pass
                
    except Exception as e:
        return Response({
            'error': f'Unexpected error: {str(e)}',
            'status': 'error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)