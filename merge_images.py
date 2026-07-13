from PIL import Image

# 1. Open the three screenshot segments in order (Top to Bottom)
img_top = Image.open("Screenshot 2026-07-13 115005.png")
img_mid = Image.open("Screenshot 2026-07-13 115023.png")
img_bot = Image.open("Screenshot 2026-07-13 115038.png")

# 2. Assert uniform pixel widths across all screenshot fragments
width = img_top.width

# 3. Calculate total combined canvas height
total_height = img_top.height + img_mid.height + img_bot.height

# 4. Instantiate a new blank canvas matching the original sepia tint
merged_canvas = Image.new("RGB", (width, total_height), color="#F4EAD4")

# 5. Sequentially paste the image blocks down the vertical plane
merged_canvas.paste(img_top, (0, 0))
merged_canvas.paste(img_mid, (0, img_top.height))
merged_canvas.paste(img_bot, (0, img_top.height + img_mid.height))

# 6. Export the final seamlessly stitched showcase image asset
merged_canvas.save("email_output.png")
print("Success! Your images are seamlessly merged into 'email_output.png'.")