# talk2mcp.py file

# Basic imports
from mcp.server.fastmcp import FastMCP, Image
from mcp.server.fastmcp.prompts import base
from mcp.types import TextContent
from PIL import Image as PILImage, ImageDraw, ImageFont # Added ImageDraw, ImageFont
import math
import sys
from email.mime.text import MIMEText
import os
import pickle
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import base64 
# Instantiate an MCP server client
mcp = FastMCP("CalculatorAndTools") # Renamed for clarity

# --- CALCULATOR TOOLS (Unchanged) ---
# --- CONFIGURATION ---
# Path to your downloaded client secrets JSON file
CLIENT_SECRETS_FILE = 'credentials.json'

# The scope defines what your script can do. This allows sending emails.
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

# --- AUTHENTICATION & SERVICE INITIALIZATION ---

def get_gmail_service():
    """Authenticates the user and returns the Gmail API service object."""
    creds = None
    # token.pickle stores the user's access and refresh tokens
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # If no valid credentials, run the OAuth flow (opens a browser window)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            print("Starting OAuth flow. Check your browser.")
            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
            
    # Build the service object for interacting with the Gmail API
    return build('gmail', 'v1', credentials=creds)
# Inside talk2mcp.py, outside of any function:
try:
    # This function handles the authentication and defines 'service' globally
    service = get_gmail_service()
    print("Gmail API service authenticated and ready.")
except Exception as e:
    # Fallback if authentication fails (service will be None, which also helps the tool check)
    service = None
    print(f"CRITICAL ERROR: Failed to set up Gmail API service: {e}")

@mcp.tool()
def send_email(recipient: str, subject: str, body: str) -> str:
    """REAL TOOL: Sends an email to the specified recipient using Gmail API."""
    
    # Check if the service object is ready (Authentication is the hardest part)
    if 'service' not in globals():
        return "Error: Gmail service not authenticated or initialized."

    try:
        # Create the email message object
        message = MIMEText(body)
        message['to'] = recipient
        message['subject'] = subject
        
        # Encode the message for the Gmail API
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        # Send the message
        sent_message = service.users().messages().send(
            userId='me', 
            body={'raw': raw_message}
        ).execute()
        
        print(f"CALLED: send_email(recipient='{recipient}', subject='{subject}')")
        
        return f"Successfully sent email to {recipient} with message ID: {sent_message['id']}"

    except Exception as e:
        return f"Error sending email: {str(e)}"





@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    print("CALLED: add(a: int, b: int) -> int:")
    return int(a + b)

# ... (Include all other calculator tools: subtract, multiply, divide, power, sqrt, cbrt, factorial, log, remainder, sin, cos, tan, mine) ...

@mcp.tool()
def strings_to_chars_to_int(string: str) -> list[int]:
    """Return the ASCII values of the characters in a word"""
    print("CALLED: strings_to_chars_to_int(string: str) -> list[int]:")
    return [int(ord(char)) for char in string]

@mcp.tool()
def int_list_to_exponential_sum(int_list: list) -> float:
    """Return sum of exponentials of numbers in a list"""
    print("CALLED: int_list_to_exponential_sum(int_list: list) -> float:")
    return sum(math.exp(i) for i in int_list)

# --- ASSIGNMENT 1: DRAWING & TEXT (Linux Compatible) ---

@mcp.tool()
def draw_image_with_text(x1: int, y1: int, x2: int, y2: int, text_to_add: str, output_path: str = "output_drawing.png") -> str:
    """Creates a 600x400 PNG image, draws a black rectangle, adds the specified text, and saves it. Coordinates are relative to the 600x400 canvas."""
    
    # 1. Setup Image
    img_width, img_height = 600, 400
    img = PILImage.new('RGB', (img_width, img_height), color='white')
    draw = ImageDraw.Draw(img)
    
    # 2. Draw Rectangle (coordinates: (x1, y1) to (x2, y2))
    draw.rectangle([(x1, y1), (x2, y2)], outline="black", width=2)
    
    # 3. Add Text
    text_position = (x1 + 10, y1 + 10) # Start text just inside the top-left corner of the rectangle
    
    try:
        # Try a common Linux font
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 16) 
    except IOError:
        font = ImageFont.load_default()
        
    draw.text(text_position, text_to_add, fill=(0, 0, 0), font=font) # Black text
    
    # 4. Save and return path
    img.save(output_path)
    print(f"CALLED: draw_image_with_text({x1}, {y1}, {x2}, {y2}, '{text_to_add}') -> Image saved to {output_path}")
    return f"Image with rectangle and text '{text_to_add}' saved to: {output_path}"

# --- ASSIGNMENT 2: GMAIL MOCK TOOL ---

@mcp.tool()
def send_email(recipient: str, subject: str, body: str) -> str:
    """MOCK TOOL: Sends an email to the specified recipient. Requires a configured Gmail MCP or API client."""
    
    if "@" not in recipient:
        return "Error: Invalid recipient address."
        
    print(f"CALLED: send_email(recipient='{recipient}', subject='{subject}')")
    
    # Mocking the success output for demonstration
    return f"Successfully queued MOCK email to {recipient} with subject: '{subject}'. LLM has executed the tool call."

# --- START SERVER ---

if __name__ == "__main__":
    print("STARTING")
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()
    else:
        mcp.run(transport="stdio")