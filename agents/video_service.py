import os
import tempfile
import random
import requests
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
from moviepy.editor import *
import time

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
def generate_speech(text, output_file):
    """Generate speech from text using OpenAI's TTS"""
    response = client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=text
    )
    response.stream_to_file(output_file)
    return output_file

def generate_image(prompt, output_file, size="1024x1024"):
    """Generate an image using DALL-E"""
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size=size,
        quality="standard",
        n=1,
    )
    
    # Download the image
    image_url = response.data[0].url
    image_response = requests.get(image_url)
    with open(output_file, 'wb') as f:
        f.write(image_response.content)
    return output_file

def generate_video(blog_content, title, output_path='media/videos', temp_dir=None):
    """
    Generate a video from blog content using OpenAI's APIs
    
    Args:
        blog_content (str): The blog content to convert to video
        title (str): Title of the blog post
        output_path (str): Directory to save the video
        temp_dir (str, optional): Temporary directory for intermediate files
        
    Returns:
        str: Path to the generated video file
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
    
    # Generate a unique filename
    video_filename = f"{title.replace(' ', '_').lower()}_{int(time.time())}.mp4"
    video_path = os.path.join(output_path, video_filename)
    
    # Create temp directory if not provided
    if temp_dir is None:
        temp_dir = tempfile.mkdtemp()
    
    try:
        # Step 1: Generate audio narration
        print("Generating audio narration...")
        audio_file = os.path.join(temp_dir, 'narration.mp3')
        generate_speech(blog_content, audio_file)
        
        # Load the audio file to get its duration
        audio = AudioFileClip(audio_file)
        audio_duration = audio.duration
        
        # Step 2: Generate title image
        print("Generating title image...")
        title_image = os.path.join(temp_dir, 'title.png')
        generate_image(
            f"A professional title image for a video about: {title}",
            title_image,
            "1792x1024"
        )
        
        # Step 3: Generate content images (one per paragraph)
        print("Generating content images...")
        paragraphs = [p.strip() for p in blog_content.split('\n\n') if p.strip()]
        image_files = []
        
        for i, para in enumerate(paragraphs[:5]):  # Limit to 5 paragraphs max
            img_file = os.path.join(temp_dir, f'content_{i}.png')
            generate_image(
                f"An image representing the following content: {para[:200]}",
                img_file,
                "1792x1024"
            )
            image_files.append(img_file)
        
        # Calculate duration per image
        num_images = 1 + len(image_files)  # Title + content images
        image_duration = min(10, max(5, audio_duration / num_images))  # 5-10 seconds per image
        
        # Step 4: Create video clips
        print("Creating video clips...")
        clips = []
        
        # Add title clip
        title_clip = ImageClip(title_image).set_duration(image_duration)
        title_clip = title_clip.resize(height=1080)
        clips.append(title_clip)
        
        # Add content clips
        for img_file in image_files:
            clip = ImageClip(img_file).set_duration(image_duration)
            clip = clip.resize(height=1080)
            clips.append(clip)
        
        # Combine all clips
        print("Combining video clips...")
        final_clip = concatenate_videoclips(clips, method="compose")
        
        # Add audio
        final_clip = final_clip.set_audio(audio)
        
        # Write the result to a file
        print("Rendering final video...")
        final_clip.write_videofile(
            video_path,
            fps=24,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile=os.path.join(temp_dir, 'temp_audio.m4a'),
            remove_temp=True,
            threads=4
        )
        
        return video_path
        
    except Exception as e:
        print(f"Error generating video: {str(e)}")
        # Clean up partial files
        if os.path.exists(video_path):
            try:
                os.remove(video_path)
            except:
                pass
        raise
    finally:
        # Clean up temporary files
        if temp_dir and os.path.exists(temp_dir):
            try:
                import shutil
                shutil.rmtree(temp_dir, ignore_errors=True)
            except:
                pass
