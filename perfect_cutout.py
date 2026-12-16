import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

p1 = r"C:/Users/Informatico/.gemini/antigravity/brain/2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e/.user_uploaded/media_1794179470057_3867a438.jpg"
im = Image.open(p1).convert("RGB")
# 2x upscale
im_2x = im.resize((im.width * 2, im.height * 2), Image.Resampling.LANCZOS)
arr = np.array(im_2x, dtype=np.float32)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

# Neutral white background:
# r, g, b all > 218 and very close to each other (low saturation)
diff_max = np.maximum(np.maximum(np.abs(r - g), np.abs(r - b)), np.abs(g - b))
is_neutral_white = (r > 218) & (g > 218) & (b > 218) & (diff_max < 16)

# Locate the gold road to protect its white dashes:
is_gold = (r > 130) & (g > 95) & (b < 100)
# Gold road is on the left half of the image
road_mask = np.zeros_like(is_gold)
road_mask[:, :int(arr.shape[1] * 0.45)] = is_gold[:, :int(arr.shape[1] * 0.45)]
road_zone = ndimage.binary_dilation(road_mask, iterations=20)

# Protect white dashes inside road
is_white_dash = is_neutral_white & road_zone & (arr[:, :, 0] > 200)

# True background pixels
bg_pixels = is_neutral_white & (~is_white_dash)

# Also do connected component from border to ensure we don't accidentally catch any enclosed letter reflections
labeled, _ = ndimage.label(bg_pixels)
border_mask = np.zeros_like(bg_pixels)
border_mask[0, :] = border_mask[-1, :] = border_mask[:, 0] = border_mask[:, -1] = True
border_labels = np.unique(labeled[border_mask])
true_bg = np.isin(labeled, border_labels)

# Also check interior holes (between F and B, inside B holes, between lines of text):
# Any neutral white region connected to background or between letters:
# If it's neutral white and not inside the road zone, it's background!
bg_all = is_neutral_white & (~road_zone) | true_bg

# Dilate background by 2 pixels to eat into the white fringe/shadow boundary
bg_dilated = ndimage.binary_dilation(bg_all, iterations=2)

# Alpha channel:
alpha = np.where(bg_dilated, 0.0, 255.0)
# Anti-alias with smooth gaussian filter
alpha_aa = ndimage.gaussian_filter(alpha, sigma=0.8)

# Color decontamination: extend colors of foreground into the boundary
fg_core = alpha_aa > 230
indices = ndimage.distance_transform_edt(~fg_core, return_distances=False, return_indices=True)
clean_rgb = np.zeros_like(arr)
for c in range(3):
    chan = arr[:, :, c]
    clean_rgb[:, :, c] = chan[indices[0], indices[1]]

out_arr = np.dstack([clean_rgb, alpha_aa]).astype(np.uint8)
clean_logo = Image.fromarray(out_arr)

# Crop
bbox = clean_logo.getbbox()
logo_trimmed = clean_logo.crop(bbox)

# Test composite on dark navy
test_navy = Image.new("RGBA", (logo_trimmed.width + 120, logo_trimmed.height + 120), (7, 29, 58, 255))
test_navy.paste(logo_trimmed, (60, 60), logo_trimmed)
p_out = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\test_perfect_cutout_navy.png"
test_navy.save(p_out)

p_saved_logo = r"C:\Users\Informatico\.gemini\antigravity\brain\2c01d92d-05bc-4c46-bf5d-8ab5b90fc13e\logo_fb_matte_navy_isolated.png"
logo_trimmed.save(p_saved_logo)
print("Saved perfect cutout test to:", p_out)
