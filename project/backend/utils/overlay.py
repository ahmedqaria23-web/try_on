import cv2
import numpy as np
from PIL import Image

def overlay_image_alpha(img, img_overlay, pos, alpha_mask):
    """Overlay img_overlay on top of img at the position specified by pos and blend using alpha_mask."""
    x, y = pos

    # Image ranges
    y1, y2 = max(0, y), min(img.shape[0], y + img_overlay.shape[0])
    x1, x2 = max(0, x), min(img.shape[1], x + img_overlay.shape[1])

    # Overlay ranges
    y1o, y2o = max(0, -y), min(img_overlay.shape[0], img_overlay.shape[0] - (y + img_overlay.shape[0] - img.shape[0]))
    x1o, x2o = max(0, -x), min(img_overlay.shape[1], img_overlay.shape[1] - (x + img_overlay.shape[1] - img.shape[1]))

    # Exit if nothing to do
    if y1 >= y2 or x1 >= x2 or y1o >= y2o or x1o >= x2o:
        return

    channels = img.shape[2]
    alpha = alpha_mask[y1o:y2o, x1o:x2o] / 255.0
    alpha_inv = 1.0 - alpha

    for c in range(channels):
        img[y1:y2, x1:x2, c] = (alpha * img_overlay[y1o:y2o, x1o:x2o, c] +
                                alpha_inv * img[y1:y2, x1:x2, c])

def process_overlay(frame, face_landmarks, glasses_img):
    h, w, _ = frame.shape
    
    # Key landmarks for eyes (approximate centers)
    # Left eye: 33, Right eye: 263 (MediaPipe indices)
    left_eye = face_landmarks.landmark[33]
    right_eye = face_landmarks.landmark[263]
    
    lx, ly = int(left_eye.x * w), int(left_eye.y * h)
    rx, ry = int(right_eye.x * w), int(right_eye.y * h)

    # Calculate angle and distance
    dY = ry - ly
    dX = rx - lx
    angle = np.degrees(np.arctan2(dY, dX))
    dist = np.sqrt((dX ** 2) + (dY ** 2))

    # Scale glasses based on distance between eyes
    # Adjust scale factor as needed based on the asset
    scale_factor = 2.5 
    new_width = int(dist * scale_factor)
    if new_width <= 0: return frame

    aspect_ratio = glasses_img.width / glasses_img.height
    new_height = int(new_width / aspect_ratio)

    # Resize glasses
    resized_glasses = glasses_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Rotate glasses
    rotated_glasses = resized_glasses.rotate(-angle, expand=True, resample=Image.Resampling.BICUBIC)

    # Convert to numpy for OpenCV
    glasses_np = np.array(rotated_glasses)
    
    # Split channels
    if glasses_np.shape[2] == 4:
        overlay_rgb = glasses_np[:, :, :3]
        overlay_alpha = glasses_np[:, :, 3]
    else:
        overlay_rgb = glasses_np
        overlay_alpha = np.ones((glasses_np.shape[0], glasses_np.shape[1])) * 255

    # Calculate position to center glasses between eyes
    center_x = (lx + rx) // 2
    center_y = (ly + ry) // 2
    
    # Offset to align glasses correctly on nose bridge
    offset_x = rotated_glasses.width // 2
    offset_y = rotated_glasses.height // 2
    
    top_left_x = center_x - offset_x
    top_left_y = center_y - offset_y

    # Overlay
    overlay_bgr = cv2.cvtColor(overlay_rgb, cv2.COLOR_RGB2BGR)
    overlay_image_alpha(frame, overlay_bgr, (top_left_x, top_left_y), overlay_alpha)
    
    return frame
