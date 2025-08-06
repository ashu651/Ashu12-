export interface User {
  _id: string;
  username: string;
  email: string;
  fullName: string;
  bio: string;
  profilePicture: string;
  followers: string[];
  following: string[];
  posts: string[];
  stats?: {
    postsCount: number;
    followersCount: number;
    followingCount: number;
  };
  isFollowing?: boolean;
  isOwnProfile?: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface Post {
  _id: string;
  user: User;
  image: string;
  caption: string;
  location?: string;
  tags: string[];
  likes: Like[];
  comments: Comment[];
  likesCount: number;
  commentsCount: number;
  isLiked?: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface Comment {
  _id: string;
  user: User;
  post: string;
  text: string;
  likes: Like[];
  likesCount: number;
  replies: Comment[];
  parentComment?: string;
  createdAt: string;
  updatedAt: string;
}

export interface Like {
  user: string;
  createdAt: string;
}

export interface AuthUser {
  id: string;
  username: string;
  email: string;
  fullName: string;
  bio: string;
  profilePicture: string;
}

export interface AuthContextType {
  user: AuthUser | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string, fullName: string) => Promise<void>;
  logout: () => void;
  isLoading: boolean;
  updateUser: (userData: Partial<AuthUser>) => void;
}

export interface ApiResponse<T = any> {
  success: boolean;
  message: string;
  data?: T;
  errors?: string[];
}

export interface PaginationMeta {
  page: number;
  limit: number;
  hasMore: boolean;
}

export interface PostsResponse {
  posts: Post[];
  pagination: PaginationMeta;
}

export interface UsersResponse {
  users: User[];
  pagination: PaginationMeta;
}

export interface CreatePostData {
  image: File;
  caption?: string;
  location?: string;
  tags?: string;
}

export interface UpdateProfileData {
  fullName?: string;
  bio?: string;
  username?: string;
}