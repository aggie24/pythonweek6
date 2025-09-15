import os
import requests
from urllib.parse import urlparse, unquote
import mimetypes

def main():
    print("=" * 50)
    print("IMAGE DOWNLOADER")
    print("=" * 50)
    
    # Prompt user for URL
    url = input("Please enter the URL of the image: ").strip()
    
    if not url:
        print("No URL provided. Exiting.")
        return
    
    # Validate URL format
    if not url.startswith(('http://', 'https://')):
        print("Invalid URL. Please include http:// or https://")
        return
    
    # Create directory if it doesn't exist
    directory = "Fetched_Images"
    try:
        os.makedirs(directory, exist_ok=True)
        print(f"Directory '{directory}' created or already exists.")
    except OSError as error:
        print(f"Error creating directory: {error}")
        return
    
    # Download the image
    try:
        print(f"Connecting to {url}...")
        
        # Set headers to mimic a browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Send GET request with timeout
        response = requests.get(url, headers=headers, timeout=10, stream=True)
        
        # Check for HTTP errors
        response.raise_for_status()
        
        # Check if content is an image
        content_type = response.headers.get('content-type', '')
        if not content_type.startswith('image/'):
            print(f"Warning: URL does not point to an image (Content-Type: {content_type})")
            # Continue anyway as some servers might not set proper content-type
        
        # Extract filename from URL or generate one
        parsed_url = urlparse(url)
        path = unquote(parsed_url.path)  # Handle URL-encoded filenames
        filename = os.path.basename(path)
        
        # If no filename in URL, generate one based on content type
        if not filename or '.' not in filename:
            # Determine extension from content type
            extension = mimetypes.guess_extension(content_type or 'application/octet-stream')
            if extension in ('.jpe', '.jpeg'):
                extension = '.jpg'
            filename = f"downloaded_image{extension or '.bin'}"
        
        # Handle duplicate filenames
        filepath = os.path.join(directory, filename)
        counter = 1
        base_name, extension = os.path.splitext(filename)
        while os.path.exists(filepath):
            filename = f"{base_name}_{counter}{extension}"
            filepath = os.path.join(directory, filename)
            counter += 1
        
        # Save the image in binary mode
        print(f"Downloading image to {filepath}...")
        with open(filepath, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:  # Filter out keep-alive chunks
                    file.write(chunk)
        
        # Verify the file was saved
        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            print(f"Successfully downloaded {os.path.getsize(filepath)} bytes")
            print(f"Image saved as: {filepath}")
        else:
            print("Download failed: File is empty or wasn't saved")
            
    except requests.exceptions.Timeout:
        print("Error: Connection timed out. The server took too long to respond.")
    except requests.exceptions.ConnectionError:
        print("Error: Connection failed. Please check your internet connection and the URL.")
    except requests.exceptions.HTTPError as err:
        print(f"Error: HTTP error occurred - {err}")
    except requests.exceptions.RequestException as err:
        print(f"Error: Something went wrong with the request - {err}")
    except IOError as err:
        print(f"Error: Failed to save the image - {err}")
    except Exception as err:
        print(f"Unexpected error: {err}")

if __name__ == "__main__":
    main()