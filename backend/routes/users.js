import express from 'express';
import {
  getUserProfile,
  toggleFollow,
  searchUsers,
  getSuggestedUsers,
  updateProfilePicture,
  getUserFollowers,
  getUserFollowing
} from '../controllers/userController.js';
import { authenticateToken } from '../middleware/auth.js';
import upload, { handleUploadError } from '../middleware/upload.js';

const router = express.Router();

// Routes
router.get('/search', authenticateToken, searchUsers);
router.get('/suggested', authenticateToken, getSuggestedUsers);
router.put('/profile-picture', 
  authenticateToken, 
  upload.single('profilePicture'), 
  handleUploadError,
  updateProfilePicture
);

router.get('/:username', authenticateToken, getUserProfile);
router.get('/:username/followers', authenticateToken, getUserFollowers);
router.get('/:username/following', authenticateToken, getUserFollowing);
router.put('/:userId/follow', authenticateToken, toggleFollow);

export default router;