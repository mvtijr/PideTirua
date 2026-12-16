import numpy as np
from PIL import Image, ImageFilter

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im = Image.open(p1).convert("RGBA")
arr = np.array(im, dtype=np.float32)

# RGB channels and background extraction
# The background is white (255, 255, 255)
# In white-background images with shadows:
# Foreground colors: Navy (R ~ 10-30, G ~ 30-50, B ~ 50-80), Gold (R ~ 160-200, G ~ 130-160, B ~ 50-80)
# White background: R > 250, G > 250, B > 250
# Soft shadow: R ~ 210-245, G ~ 210-245, B ~ 210-245 (neutral gray)

# Color demultiplication from white:
# C_obs = alpha * C_fg + (1 - alpha) * 255
# => 255 - C_obs = alpha * (255 - C_fg)
# If background is white (255, 255, 255):
# Minimum difference from 255 indicates opacity
diff_from_white = 255.0 - np.min(arr[:, :, :3], axis=2)

# Thresholds:
# Any pixel where diff_from_white is very small (< 4) is pure background (alpha=0)
# Pixels with diff_from_white > 30 are definitely opaque foreground
# Soft transition for shadows between 4 and 35
alpha = np.zeros_like(diff_from_white)
# Shadow and foreground opacity curve
mask_bg = diff_from_white < 5.0
mask_trans = (diff_from_white >= 5.0) & (diff_from_white < 45.0)
mask_fg = diff_from_white >= 45.0

alpha[mask_fg] = 255.0
# Smooth curve for shadow
t = (diff_from_white[mask_trans] - 5.0) / 40.0
alpha[mask_trans] = (t ** 1.3) * 255.0

# Now color un-multiplication from white for semi-transparent edge pixels:
# C_fg = (C_obs - (1 - a) * 255) / a
a_norm = alpha / 255.0
rgb = arr[:, :, :3]
unmixed_rgb = np.zeros_like(rgb)

for c in range(3):
    # For high alpha, direct color
    unmixed = (rgb[:, :, c] - (1.0 - a_norm) * 255.0) / np.maximum(a_norm, 1e-4)
    unmixed = np.clip(unmixed, 0.0, 255.0)
    unmixed_rgb[:, :, c] = unmixed

out_arr = np.dstack([unmixed_rgb, alpha]).astype(np.uint8)
logo_clean = Image.fromarray(out_arr)

# Trim transparent bounding box
bbox = logo_clean.getbbox()
print("Trimmed bbox:", bbox)
logo_trimmed = logo_clean.crop(bbox)

# Upscale logo 2x with Lanczos for 4K crispness
w, h = logo_trimmed.size
logo_2k = logo_trimmed.resize((w * 2, h * 2), Image.Resampling.LANCZOS)
# Subtle unsharp mask on RGB only
r, g, b, a = logo_2k.split()
rgb_sharp = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=1.2, percent=105, threshold=2))
sr, sg, sb = rgb_sharp.split()
logo_final = Image.merge("RGBA", (sr, sg, sb, a))

out_path = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_3d_cutout.png"
logo_final.save(out_path)
print("Saved clean cutout:", out_path, "Size:", logo_final.size)
