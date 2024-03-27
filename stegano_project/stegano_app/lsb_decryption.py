from PIL import Image

def authenticate(password):
    # Simple password validation
    return password == "secret"

def extract_lsb(stego_image, data_length, password):
    if not authenticate(password):
        print("Authentication failed. Access denied.")
        return ""

    data = ''
    width, height = stego_image.size
    data_index = 0

    for y in range(height):
        for x in range(width):
            pixel = stego_image.getpixel((x, y))
            for i in range(3):  # Extract data from RGB channels
                data += str(pixel[i] & 1)
                data_index += 1
                if data_index == data_length:
                    return data