from PIL import Image

# Function to embed data using Pixel Value Differencing (PVD)
def embed_pvd(cover_image, data):
    stego_image = cover_image.copy()
    width, height = cover_image.size
    data_index = 0

    for y in range(height):
        for x in range(width):
            pixel = list(stego_image.getpixel((x, y)))
            if data_index < len(data):
                diff = pixel[0] - pixel[1]  # Calculate the difference between R and G channels
                bit = int(data[data_index])
                if diff >= 0 and bit == 0:
                    diff -= 1
                elif diff < 0 and bit == 1:
                    diff += 1
                pixel[0] = pixel[1] + diff
                data_index += 1
            stego_image.putpixel((x, y), tuple(pixel))

    return stego_image

def authenticate(password):
    # Simple password validation
    return password == "secret"

# Function to embed data using Least Significant Bit (LSB)
def embed_lsb(cover_image, data, password):
    if not authenticate(password):
        print("Authentication failed. Access denied.")
        return cover_image

    stego_image = cover_image.copy()
    width, height = cover_image.size
    data_index = 0

    for y in range(height):
        for x in range(width):
            pixel = list(stego_image.getpixel((x, y)))
            for i in range(3):  # Embed data in RGB channels
                if data_index < len(data):
                    pixel[i] = (pixel[i] & 0xFE) | int(data[data_index])
                    data_index += 1
            stego_image.putpixel((x, y), tuple(pixel))

    return stego_image