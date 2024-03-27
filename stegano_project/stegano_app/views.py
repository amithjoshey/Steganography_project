from django.shortcuts import render
import stepic
from PIL import Image # importing the Image module from the PIL library.
import io
lenx=0


def index(request):
    return render(request, 'index.html')

def encryption_view(request):
    global lenx
    message = ''
    if request.method == 'POST':
        text = request.POST['text']
        passw= request.POST['pass']
        image_file = request.FILES['image']
        image = Image.open(image_file)
        
        # Convert to PNG if not already in that format
        if image.format != 'PNG':  # checks whether the image format is not PNG.
            image = image.convert('RGBA')
            # image is converted to RGBA mode if it's not already
            # This ensures the image has the correct color channels.
            buffer = io.BytesIO()
            # A BytesIO object is created,
            # which is a binary stream (an in-memory bytes buffer).
            image.save(buffer, format="PNG")
            image = Image.open(buffer)


        if not authenticate(passw):
            message='Authentication failed. Access denied'
        else:
            # hide text in image
            encoded_image,lenx = embed_pvd(image, text, passw)
            # save the new image in a project folder
            image_path = 'project_folder/encrypted_images/' + 'encoded_' + image_file.name
            encoded_image.save(image_path, format="PNG")
            message = 'Text has been encrypted in the image.'

    return render(request, 'encryption.html', {'message': message})

def decryption_view(request):
    text = ''
    if request.method == 'POST':
        passw= request.POST['pass']
        image_file = request.FILES['image']
        image = Image.open(image_file)
        
        # Convert to PNG if not already in that format
        if image.format != 'PNG':#checks whether the image format is not PNG.
            image = image.convert('RGBA')
            #image is converted to RGBA mode if it's not already
            #This ensures the image has the correct color channels.
            buffer = io.BytesIO()
            #A BytesIO object is created,
            # which is a binary stream (an in-memory bytes buffer).
            image.save(buffer, format="PNG")
            image = Image.open(buffer)
        if not authenticate(passw):
            text='Authentication failed. Access denied'
        else:
        # extract text from image
            etext = extract_lsb(image,lenx,passw)
            text=binary_to_string(etext)

    return render(request, 'decryption.html', {'text': text})

#####################################################################################

# Password authentication function
def authenticate(password):
    # Simple password validation
    return password == "secret"

# Convert string data to binary
def string_to_binary(data):
    binary_data = ''.join(format(ord(char), '08b') for char in data)
    return binary_data

# Convert binary data to string
def binary_to_string(data):
    str_data = ''
    for i in range(0, len(data), 8):
        byte = data[i:i + 8]
        str_data += chr(int(byte, 2))
    return str_data

#####################################################################################

# Function to embed data using Pixel Value Differencing (PVD)
def embed_pvd(cover_image, data, password):
    data=string_to_binary(data)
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
    return embed_lsb(stego_image,data,password)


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

    return stego_image,len(data)
#####################################################################################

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
                
#####################################################################################
