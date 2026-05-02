import os
import pickle
import google_auth_oauthlib.flow
import googleapiclient.discovery
from google.auth.transport.requests import Request
import json
from datetime import datetime

def get_authenticated_service():
    scopes = ["https://www.googleapis.com/auth/youtube.force-ssl"]
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
            
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                "client_secret.json", scopes)
            creds = flow.run_local_server(port=0)
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    return googleapiclient.discovery.build("youtube", "v3", credentials=creds)

def fetch_all_videos(youtube):
    # 1. Get channel's upload playlist ID
    channels_response = youtube.channels().list(
        mine=True,
        part="contentDetails,snippet"
    ).execute()
    
    if not channels_response.get("items"):
        print("No channel found.")
        return []
        
    channel = channels_response["items"][0]
    uploads_playlist_id = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    channel_title = channel["snippet"]["title"]
    print(f"Fetching videos from channel: {channel_title}")

    videos = []
    next_page_token = None
    
    while True:
        playlist_items_response = youtube.playlistItems().list(
            playlistId=uploads_playlist_id,
            part="snippet",
            maxResults=50,
            pageToken=next_page_token
        ).execute()
        
        for item in playlist_items_response["items"]:
            snippet = item["snippet"]
            videos.append({
                "title": snippet["title"],
                "description": snippet["description"],
                "publishedAt": snippet["publishedAt"],
                "videoId": snippet["resourceId"]["videoId"]
            })
            
        next_page_token = playlist_items_response.get("nextPageToken")
        if not next_page_token:
            break
            
    return videos

if __name__ == "__main__":
    youtube = get_authenticated_service()
    videos = fetch_all_videos(youtube)
    print(f"Total videos found: {len(videos)}")
    
    # Save raw data for processing
    with open('channel_videos.json', 'w', encoding='utf-8') as f:
        json.dump(videos, f, ensure_ascii=False, indent=2)
    
    print("Videos data saved to channel_videos.json")
