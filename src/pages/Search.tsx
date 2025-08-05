import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Search as SearchIcon, Users, UserPlus } from 'lucide-react';
import { User } from '../types';
import { usersAPI } from '../utils/api';
import LoadingSpinner from '../components/LoadingSpinner';

const Search: React.FC = () => {
  const [query, setQuery] = useState('');
  const [searchResults, setSearchResults] = useState<User[]>([]);
  const [suggestedUsers, setSuggestedUsers] = useState<User[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadSuggestedUsers();
  }, []);

  useEffect(() => {
    const debounceTimer = setTimeout(() => {
      if (query.trim()) {
        searchUsers();
      } else {
        setSearchResults([]);
      }
    }, 300);

    return () => clearTimeout(debounceTimer);
  }, [query]);

  const loadSuggestedUsers = async () => {
    try {
      setIsLoading(true);
      const response = await usersAPI.getSuggestedUsers(20);
      if (response.data.success) {
        setSuggestedUsers(response.data.data.users);
      }
    } catch (error) {
      console.error('Error loading suggested users:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const searchUsers = async () => {
    try {
      setIsSearching(true);
      const response = await usersAPI.searchUsers(query.trim());
      if (response.data.success) {
        setSearchResults(response.data.data.users);
      }
    } catch (error) {
      console.error('Error searching users:', error);
    } finally {
      setIsSearching(false);
    }
  };

  const handleFollow = async (userId: string) => {
    try {
      await usersAPI.toggleFollow(userId);
      
      // Update both search results and suggested users
      setSearchResults(prev => prev.filter(user => user._id !== userId));
      setSuggestedUsers(prev => prev.filter(user => user._id !== userId));
    } catch (error) {
      console.error('Error following user:', error);
    }
  };

  const UserCard: React.FC<{ user: User }> = ({ user }) => (
    <div className="flex items-center justify-between p-4 bg-white rounded-lg border">
      <Link
        to={`/profile/${user.username}`}
        className="flex items-center space-x-4 flex-1 min-w-0"
      >
        <img
          src={user.profilePicture}
          alt={user.fullName}
          className="w-12 h-12 avatar"
        />
        <div className="min-w-0 flex-1">
          <h3 className="font-semibold text-gray-900 truncate">
            {user.username}
          </h3>
          <p className="text-sm text-gray-600 truncate">
            {user.fullName}
          </p>
          {user.bio && (
            <p className="text-sm text-gray-500 truncate mt-1">
              {user.bio}
            </p>
          )}
        </div>
      </Link>
      <button
        onClick={() => handleFollow(user._id)}
        className="ml-4 btn-primary flex items-center space-x-2"
      >
        <UserPlus size={16} />
        <span>Follow</span>
      </button>
    </div>
  );

  if (isLoading) {
    return (
      <div className="pt-16">
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="pt-16 min-h-screen bg-gray-50">
      <div className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <SearchIcon className="mx-auto h-12 w-12 text-blue-600 mb-4" />
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Discover People</h1>
          <p className="text-gray-600">Find and connect with amazing people on Snapzy</p>
        </div>

        {/* Search Bar */}
        <div className="relative mb-8">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <SearchIcon className="h-5 w-5 text-gray-400" />
          </div>
          <input
            type="text"
            placeholder="Search for users..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
          />
          {isSearching && (
            <div className="absolute inset-y-0 right-0 pr-3 flex items-center">
              <div className="w-5 h-5 border-2 border-blue-200 border-t-blue-500 rounded-full spinner"></div>
            </div>
          )}
        </div>

        {/* Search Results */}
        {query.trim() && (
          <div className="mb-8">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Search Results
            </h2>
            {searchResults.length === 0 && !isSearching ? (
              <div className="text-center py-8 bg-white rounded-lg border">
                <Users className="mx-auto h-12 w-12 text-gray-400 mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">
                  No users found
                </h3>
                <p className="text-gray-600">
                  Try searching with a different keyword
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {searchResults.map((user) => (
                  <UserCard key={user._id} user={user} />
                ))}
              </div>
            )}
          </div>
        )}

        {/* Suggested Users */}
        {!query.trim() && suggestedUsers.length > 0 && (
          <div>
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Suggested for you
            </h2>
            <div className="space-y-4">
              {suggestedUsers.map((user) => (
                <UserCard key={user._id} user={user} />
              ))}
            </div>
          </div>
        )}

        {/* Empty State */}
        {!query.trim() && suggestedUsers.length === 0 && (
          <div className="text-center py-12 bg-white rounded-lg border">
            <Users className="mx-auto h-12 w-12 text-gray-400 mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              No suggestions available
            </h3>
            <p className="text-gray-600">
              Check back later for new people to follow
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Search;