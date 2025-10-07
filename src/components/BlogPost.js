import React, { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import axios from 'axios';

const BlogPost = () => {
  const [blogContent, setBlogContent] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchBlogPost = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/blog-post/');
        if (response.data.status === 'success') {
          setBlogContent(response.data.content);
        } else {
          setError('No blog post found');
        }
      } catch (err) {
        setError('Error fetching blog post');
        console.error('Error:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchBlogPost();
  }, []);

  if (loading) {
    return <div className="loading">Loading blog post...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  return (
    <div className="blog-post">
      <div className="blog-content">
        <ReactMarkdown>{blogContent}</ReactMarkdown>
      </div>
    </div>
  );
};

export default BlogPost;
