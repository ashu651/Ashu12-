import express from 'express';
import { body } from 'express-validator';
import {
  createPost,
  getFeed,
  getPost,
  toggleLike,
  addComment,
  deletePost,
  getUserPosts
} from '../controllers/postController.js';
import { authenticateToken } from '../middleware/auth.js';
import upload, { handleUploadError } from '../middleware/upload.js';

const router = express.Router();

// Validation rules
const createPostValidation = [
  body('caption')
    .optional()
    .isLength({ max: 2200 })
    .withMessage('Caption cannot exceed 2200 characters'),
  body('location')
    .optional()
    .isLength({ max: 100 })
    .withMessage('Location cannot exceed 100 characters')
];

const commentValidation = [
  body('text')
    .notEmpty()
    .withMessage('Comment text is required')
    .isLength({ max: 500 })
    .withMessage('Comment cannot exceed 500 characters')
    .trim()
];

// Routes
router.post('/', 
  authenticateToken, 
  upload.single('image'), 
  handleUploadError,
  createPostValidation, 
  createPost
);

router.get('/feed', authenticateToken, getFeed);
router.get('/user/:username', authenticateToken, getUserPosts);
router.get('/:id', authenticateToken, getPost);
router.put('/:id/like', authenticateToken, toggleLike);
router.post('/:id/comments', authenticateToken, commentValidation, addComment);
router.delete('/:id', authenticateToken, deletePost);

export default router;