import os
import pickle
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def get_authenticated_service():
    creds = None
    token_file = "token.pickle"
    secrets_file = "client_secrets.json"

    if not os.path.exists(secrets_file):
        raise FileNotFoundError(
            f"Error: '{secrets_file}' not found. Place your OAuth JSON file in the project folder."
        )

    if os.path.exists(token_file):
        with open(token_file, "rb") as token:
            creds = pickle.load(token)

    # First-time authorization triggers browser authentication
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(secrets_file, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_file, "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)

def upload_short(video_file, title, description, tags=None):
    if not os.path.exists(video_file):
        print(f"Error: Video file '{video_file}' not found.")
        return

    youtube = get_authenticated_service()

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags or ["AI", "Tech", "Shorts"],
            "categoryId": "28"  # Science & Technology
        },
        "status": {
            "privacyStatus": "public",  # Kept 'private' for initial validation
            "selfDeclaredMadeForKids": False
        }
    }

    media = MediaFileUpload(video_file, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    print("Uploading video to YouTube...")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Uploaded: {int(status.progress() * 100)}%")

    print(f"\nUpload complete. Video ID: {response.get('id')}")
    print(f"Link: https://youtu.be/{response.get('id')}")

if __name__ == "__main__":
    upload_short(
        video_file="final_english_short.mp4",
        title="Mind-Blowing AI Innovation! #Shorts",
        description="Created and uploaded fully via automated AI pipeline. #AI #Tech #Shorts",
        tags=["AI", "Artificial Intelligence", "Shorts", "Tech Trends"]
    )