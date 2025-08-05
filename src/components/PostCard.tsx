import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Heart, MessageCircle, Send, Bookmark, MoreHorizontal } from 'lucide-react';
import { Post, Comment } from '../types';
import { postsAPI } from '../utils/api';
import toast from 'react-hot-toast';

interface PostCardProps {
  post: Post;
  onLike?: (postId: string, isLiked: boolean) => void;
  onComment?: (postId: string, comment: Comment) => void;
}

const PostCard: React.FC<PostCardProps> = ({ post, onLike, onComment }) => {
  const [isLiked, setIsLiked] = useState(post.isLiked || false);
  const [likesCount, setLikesCount] = useState(post.likesCount);
  const [showComments, setShowComments] = useState(false);
  const [commentText, setCommentText] = useState('');
  const [isSubmittingComment, setIsSubmittingComment] = useState(false);

  const handleLike = async () => {
    try {
      const response = await postsAPI.toggleLike(post._id);
      if (response.data.success) {
        const newIsLiked = response.data.data.isLiked;
        const newLikesCount = response.data.data.likesCount;
        
        setIsLiked(newIsLiked);
        setLikesCount(newLikesCount);
        
        if (onLike) {
          onLike(post._id, newIsLiked);
        }
      }
    } catch (error) {
      console.error('Error toggling like:', error);
    }
  };

  const handleComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!commentText.trim()) return;

    try {
      setIsSubmittingComment(true);
      const response = await postsAPI.addComment(post._id, commentText.trim());
      
      if (response.data.success) {
        const newComment = response.data.data.comment;
        setCommentText('');
        toast.success('Comment added successfully');
        
        if (onComment) {
          onComment(post._id, newComment);
        }
      }
    } catch (error) {
      console.error('Error adding comment:', error);
    } finally {
      setIsSubmittingComment(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInMs = now.getTime() - date.getTime();
    const diffInHours = diffInMs / (1000 * 60 * 60);
    const diffInDays = diffInHours / 24;

    if (diffInHours < 1) {
      return 'Just now';
    } else if (diffInHours < 24) {
      return `${Math.floor(diffInHours)}h`;
    } else if (diffInDays < 7) {
      return `${Math.floor(diffInDays)}d`;
    } else {
      return date.toLocaleDateString();
    }
  };

  return (
    <div className="card max-w-lg mx-auto mb-8">
      {/* Post Header */}
      <div className="flex items-center justify-between p-4">
        <Link 
          to={`/profile/${post.user.username}`}
          className="flex items-center space-x-3"
        >
          <img
            src={post.user.profilePicture}
            alt={post.user.fullName}
            className="w-10 h-10 avatar"
          />
          <div>
            <p className="font-semibold text-gray-900">{post.user.username}</p>
            {post.location && (
              <p className="text-sm text-gray-500">{post.location}</p>
            )}
          </div>
        </Link>
        <button className="p-2 hover:bg-gray-100 rounded-full">
          <MoreHorizontal size={20} className="text-gray-600" />
        </button>
      </div>

      {/* Post Image */}
      <div className="relative">
        <img
          src={post.image}
          alt={post.caption}
          className="w-full h-auto object-cover"
          onDoubleClick={handleLike}
        />
      </div>

      {/* Post Actions */}
      <div className="p-4">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-4">
            <button
              onClick={handleLike}
              className={`transition-colors ${
                isLiked ? 'text-red-500' : 'text-gray-700 hover:text-gray-900'
              }`}
            >
              <Heart size={24} fill={isLiked ? 'currentColor' : 'none'} />
            </button>
            <button 
              onClick={() => setShowComments(!showComments)}
              className="text-gray-700 hover:text-gray-900"
            >
              <MessageCircle size={24} />
            </button>
            <button className="text-gray-700 hover:text-gray-900">
              <Send size={24} />
            </button>
          </div>
          <button className="text-gray-700 hover:text-gray-900">
            <Bookmark size={24} />
          </button>
        </div>

        {/* Likes Count */}
        {likesCount > 0 && (
          <p className="font-semibold text-gray-900 mb-2">
            {likesCount === 1 ? '1 like' : `${likesCount} likes`}
          </p>
        )}

        {/* Caption */}
        {post.caption && (
          <div className="mb-2">
            <span className="font-semibold text-gray-900 mr-2">
              {post.user.username}
            </span>
            <span className="text-gray-700">{post.caption}</span>
          </div>
        )}

        {/* Tags */}
        {post.tags && post.tags.length > 0 && (
          <div className="mb-2">
            {post.tags.map((tag, index) => (
              <span key={index} className="text-blue-600 mr-2">
                #{tag}
              </span>
            ))}
          </div>
        )}

        {/* Comments Preview */}
        {post.comments && post.comments.length > 0 && (
          <div className="mb-2">
            <button
              onClick={() => setShowComments(!showComments)}
              className="text-gray-500 hover:text-gray-700 text-sm"
            >
              View all {post.commentsCount} comments
            </button>
            
            {!showComments && post.comments.slice(0, 2).map((comment) => (
              <div key={comment._id} className="mt-1">
                <span className="font-semibold text-gray-900 mr-2 text-sm">
                  {comment.user.username}
                </span>
                <span className="text-gray-700 text-sm">{comment.text}</span>
              </div>
            ))}
          </div>
        )}

        {/* Timestamp */}
        <p className="text-xs text-gray-500 uppercase tracking-wide">
          {formatDate(post.createdAt)}
        </p>

        {/* Comments Section */}
        {showComments && (
          <div className="mt-4 border-t pt-4">
            <div className="max-h-60 overflow-y-auto space-y-2 mb-4">
              {post.comments.map((comment) => (
                <div key={comment._id} className="flex items-start space-x-2">
                  <img
                    src={comment.user.profilePicture}
                    alt={comment.user.fullName}
                    className="w-6 h-6 avatar mt-1"
                  />
                  <div className="flex-1">
                    <div className="bg-gray-100 rounded-lg px-3 py-2">
                      <span className="font-semibold text-sm">
                        {comment.user.username}
                      </span>
                      <p className="text-sm text-gray-700">{comment.text}</p>
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      {formatDate(comment.createdAt)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Add Comment */}
        <form onSubmit={handleComment} className="flex items-center space-x-2 mt-4 pt-4 border-t">
          <input
            type="text"
            placeholder="Add a comment..."
            value={commentText}
            onChange={(e) => setCommentText(e.target.value)}
            className="flex-1 bg-transparent text-sm focus:outline-none"
            disabled={isSubmittingComment}
          />
          {commentText.trim() && (
            <button
              type="submit"
              disabled={isSubmittingComment}
              className="text-blue-600 font-semibold text-sm hover:text-blue-700 disabled:opacity-50"
            >
              {isSubmittingComment ? 'Posting...' : 'Post'}
            </button>
          )}
        </form>
      </div>
    </div>
  );
};

export default PostCard;