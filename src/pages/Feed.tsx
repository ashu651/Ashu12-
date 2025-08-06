import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Camera, Users } from 'lucide-react';
import PostCard from '../components/PostCard';
import LoadingSpinner from '../components/LoadingSpinner';
import { Post, Comment, User } from '../types';
import { postsAPI, usersAPI } from '../utils/api';

const Feed: React.FC = () => {
  const [posts, setPosts] = useState<Post[]>([]);
  const [suggestedUsers, setSuggestedUsers] = useState<User[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [page, setPage] = useState(1);

  useEffect(() => {
    loadFeed();
    loadSuggestedUsers();
  }, []);

  const loadFeed = async () => {
    try {
      setIsLoading(true);
      const response = await postsAPI.getFeed(1, 10);
      if (response.data.success) {
        setPosts(response.data.data.posts);
        setHasMore(response.data.data.pagination.hasMore);
      }
    } catch (error) {
      console.error('Error loading feed:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const loadSuggestedUsers = async () => {
    try {
      const response = await usersAPI.getSuggestedUsers(5);
      if (response.data.success) {
        setSuggestedUsers(response.data.data.users);
      }
    } catch (error) {
      console.error('Error loading suggested users:', error);
    }
  };

  const loadMore = async () => {
    if (isLoadingMore || !hasMore) return;

    try {
      setIsLoadingMore(true);
      const nextPage = page + 1;
      const response = await postsAPI.getFeed(nextPage, 10);
      
      if (response.data.success) {
        setPosts(prev => [...prev, ...response.data.data.posts]);
        setHasMore(response.data.data.pagination.hasMore);
        setPage(nextPage);
      }
    } catch (error) {
      console.error('Error loading more posts:', error);
    } finally {
      setIsLoadingMore(false);
    }
  };

  const handleLike = (postId: string, isLiked: boolean) => {
    setPosts(prev => prev.map(post => {
      if (post._id === postId) {
        return {
          ...post,
          isLiked,
          likesCount: isLiked ? post.likesCount + 1 : post.likesCount - 1
        };
      }
      return post;
    }));
  };

  const handleComment = (postId: string, comment: Comment) => {
    setPosts(prev => prev.map(post => {
      if (post._id === postId) {
        return {
          ...post,
          comments: [...post.comments, comment],
          commentsCount: post.commentsCount + 1
        };
      }
      return post;
    }));
  };

  const handleFollow = async (userId: string) => {
    try {
      await usersAPI.toggleFollow(userId);
      setSuggestedUsers(prev => prev.filter(user => user._id !== userId));
    } catch (error) {
      console.error('Error following user:', error);
    }
  };

  if (isLoading) {
    return (
      <div className="pt-16">
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="pt-16 min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Main Feed */}
          <div className="flex-1 max-w-2xl mx-auto lg:mx-0">
            {posts.length === 0 ? (
              <div className="text-center py-12">
                <Camera className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">
                  No posts yet
                </h3>
                <p className="text-gray-600 mb-4">
                  Follow some users to see their posts in your feed, or{' '}
                  <Link to="/upload" className="text-blue-600 hover:text-blue-500">
                    create your first post
                  </Link>
                  .
                </p>
                <Link
                  to="/search"
                  className="btn-primary inline-flex items-center"
                >
                  <Users className="w-4 h-4 mr-2" />
                  Find people to follow
                </Link>
              </div>
            ) : (
              <>
                {posts.map((post) => (
                  <PostCard
                    key={post._id}
                    post={post}
                    onLike={handleLike}
                    onComment={handleComment}
                  />
                ))}

                {/* Load More Button */}
                {hasMore && (
                  <div className="text-center py-8">
                    <button
                      onClick={loadMore}
                      disabled={isLoadingMore}
                      className="btn-secondary disabled:opacity-50"
                    >
                      {isLoadingMore ? 'Loading...' : 'Load more posts'}
                    </button>
                  </div>
                )}
              </>
            )}
          </div>

          {/* Sidebar */}
          <div className="w-full lg:w-80 space-y-6">
            {/* Quick Actions */}
            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                Quick Actions
              </h3>
              <div className="space-y-3">
                <Link
                  to="/upload"
                  className="w-full btn-primary flex items-center justify-center"
                >
                  <Camera className="w-4 h-4 mr-2" />
                  Share a photo
                </Link>
                <Link
                  to="/search"
                  className="w-full btn-secondary flex items-center justify-center"
                >
                  <Users className="w-4 h-4 mr-2" />
                  Find friends
                </Link>
              </div>
            </div>

            {/* Suggested Users */}
            {suggestedUsers.length > 0 && (
              <div className="card p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">
                    Suggested for you
                  </h3>
                  <Link
                    to="/search"
                    className="text-sm text-blue-600 hover:text-blue-500"
                  >
                    See all
                  </Link>
                </div>
                <div className="space-y-3">
                  {suggestedUsers.map((user) => (
                    <div key={user._id} className="flex items-center justify-between">
                      <Link
                        to={`/profile/${user.username}`}
                        className="flex items-center space-x-3 flex-1 min-w-0"
                      >
                        <img
                          src={user.profilePicture}
                          alt={user.fullName}
                          className="w-10 h-10 avatar"
                        />
                        <div className="min-w-0 flex-1">
                          <p className="text-sm font-medium text-gray-900 truncate">
                            {user.username}
                          </p>
                          <p className="text-sm text-gray-500 truncate">
                            {user.fullName}
                          </p>
                        </div>
                      </Link>
                      <button
                        onClick={() => handleFollow(user._id)}
                        className="ml-3 text-sm text-blue-600 hover:text-blue-700 font-medium"
                      >
                        Follow
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* App Info */}
            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">
                About Snapzy
              </h3>
              <p className="text-sm text-gray-600 mb-4">
                Share your moments with friends and discover amazing content from people around the world.
              </p>
              <div className="text-xs text-gray-500 space-y-1">
                <p>© 2024 Snapzy</p>
                <div className="flex space-x-4">
                  <a href="#" className="hover:text-gray-700">About</a>
                  <a href="#" className="hover:text-gray-700">Help</a>
                  <a href="#" className="hover:text-gray-700">Privacy</a>
                  <a href="#" className="hover:text-gray-700">Terms</a>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Feed;