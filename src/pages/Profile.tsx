import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Settings, Grid, Camera, UserPlus, UserMinus } from 'lucide-react';
import { User, Post } from '../types';
import { usersAPI, postsAPI } from '../utils/api';
import { useAuth } from '../context/AuthContext';
import LoadingSpinner from '../components/LoadingSpinner';

const Profile: React.FC = () => {
  const { username } = useParams<{ username: string }>();
  const { user: currentUser } = useAuth();
  
  const [profile, setProfile] = useState<User | null>(null);
  const [posts, setPosts] = useState<Post[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoadingPosts, setIsLoadingPosts] = useState(true);
  const [isFollowing, setIsFollowing] = useState(false);

  useEffect(() => {
    if (username) {
      loadProfile();
      loadPosts();
    }
  }, [username]);

  const loadProfile = async () => {
    try {
      setIsLoading(true);
      const response = await usersAPI.getUserProfile(username!);
      if (response.data.success) {
        const userData = response.data.data.user;
        setProfile(userData);
        setIsFollowing(userData.isFollowing || false);
      }
    } catch (error) {
      console.error('Error loading profile:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const loadPosts = async () => {
    try {
      setIsLoadingPosts(true);
      const response = await postsAPI.getUserPosts(username!, 1, 12);
      if (response.data.success) {
        setPosts(response.data.data.posts);
      }
    } catch (error) {
      console.error('Error loading posts:', error);
    } finally {
      setIsLoadingPosts(false);
    }
  };

  const handleFollow = async () => {
    if (!profile) return;
    
    try {
      await usersAPI.toggleFollow(profile._id);
      setIsFollowing(!isFollowing);
      
      // Update follower count
      setProfile(prev => {
        if (!prev) return prev;
        const newFollowersCount = isFollowing 
          ? (prev.stats?.followersCount || 0) - 1
          : (prev.stats?.followersCount || 0) + 1;
        
        return {
          ...prev,
          stats: {
            ...prev.stats!,
            followersCount: newFollowersCount
          }
        };
      });
    } catch (error) {
      console.error('Error toggling follow:', error);
    }
  };

  if (isLoading) {
    return (
      <div className="pt-16">
        <LoadingSpinner />
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="pt-16 min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">User not found</h2>
          <p className="text-gray-600">The user you're looking for doesn't exist.</p>
        </div>
      </div>
    );
  }

  const isOwnProfile = currentUser?.username === username;

  return (
    <div className="pt-16 min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Profile Header */}
        <div className="bg-white rounded-lg shadow-md p-8 mb-8">
          <div className="flex flex-col md:flex-row items-center md:items-start space-y-6 md:space-y-0 md:space-x-8">
            {/* Profile Picture */}
            <div className="flex-shrink-0">
              <img
                src={profile.profilePicture}
                alt={profile.fullName}
                className="w-32 h-32 avatar"
              />
            </div>

            {/* Profile Info */}
            <div className="flex-1 text-center md:text-left">
              <div className="flex flex-col md:flex-row md:items-center md:space-x-4 mb-4">
                <h1 className="text-2xl font-bold text-gray-900 mb-2 md:mb-0">
                  {profile.username}
                </h1>
                
                {isOwnProfile ? (
                  <Link
                    to="/settings"
                    className="btn-secondary inline-flex items-center justify-center"
                  >
                    <Settings size={16} className="mr-2" />
                    Edit Profile
                  </Link>
                ) : (
                  <button
                    onClick={handleFollow}
                    className={`btn-${isFollowing ? 'secondary' : 'primary'} inline-flex items-center justify-center`}
                  >
                    {isFollowing ? (
                      <>
                        <UserMinus size={16} className="mr-2" />
                        Unfollow
                      </>
                    ) : (
                      <>
                        <UserPlus size={16} className="mr-2" />
                        Follow
                      </>
                    )}
                  </button>
                )}
              </div>

              {/* Stats */}
              <div className="flex justify-center md:justify-start space-x-8 mb-4">
                <div className="text-center">
                  <div className="font-bold text-xl text-gray-900">
                    {profile.stats?.postsCount || 0}
                  </div>
                  <div className="text-gray-600 text-sm">Posts</div>
                </div>
                <div className="text-center">
                  <div className="font-bold text-xl text-gray-900">
                    {profile.stats?.followersCount || 0}
                  </div>
                  <div className="text-gray-600 text-sm">Followers</div>
                </div>
                <div className="text-center">
                  <div className="font-bold text-xl text-gray-900">
                    {profile.stats?.followingCount || 0}
                  </div>
                  <div className="text-gray-600 text-sm">Following</div>
                </div>
              </div>

              {/* Bio */}
              <div>
                <h2 className="font-semibold text-gray-900 mb-1">
                  {profile.fullName}
                </h2>
                {profile.bio && (
                  <p className="text-gray-700 whitespace-pre-wrap">
                    {profile.bio}
                  </p>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Posts Section */}
        <div className="bg-white rounded-lg shadow-md overflow-hidden">
          {/* Section Header */}
          <div className="border-b border-gray-200 p-6">
            <div className="flex items-center justify-center space-x-2">
              <Grid size={20} className="text-gray-600" />
              <span className="font-semibold text-gray-900">Posts</span>
            </div>
          </div>

          {/* Posts Grid */}
          <div className="p-6">
            {isLoadingPosts ? (
              <div className="flex justify-center py-12">
                <LoadingSpinner size="md" />
              </div>
            ) : posts.length === 0 ? (
              <div className="text-center py-12">
                <Camera className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">
                  {isOwnProfile ? "You haven't posted anything yet" : "No posts yet"}
                </h3>
                {isOwnProfile && (
                  <p className="text-gray-600 mb-4">
                    Share your first photo to get started
                  </p>
                )}
                {isOwnProfile && (
                  <Link to="/upload" className="btn-primary">
                    Share your first post
                  </Link>
                )}
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {posts.map((post) => (
                  <div
                    key={post._id}
                    className="aspect-square bg-gray-100 rounded-lg overflow-hidden cursor-pointer hover:opacity-80 transition-opacity group relative"
                  >
                    <img
                      src={post.image}
                      alt={post.caption}
                      className="w-full h-full object-cover"
                    />
                    
                    {/* Hover Overlay */}
                    <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-30 transition-all duration-200 flex items-center justify-center opacity-0 group-hover:opacity-100">
                      <div className="text-white text-center">
                        <div className="flex items-center space-x-4">
                          <span className="flex items-center">
                            <svg className="w-5 h-5 mr-1" fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clipRule="evenodd" />
                            </svg>
                            {post.likesCount}
                          </span>
                          <span className="flex items-center">
                            <svg className="w-5 h-5 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                            </svg>
                            {post.commentsCount}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Profile;