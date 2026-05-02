import os
import sys
import io
import pickle
from datetime import datetime
import google_auth_oauthlib.flow
import googleapiclient.discovery
from google.auth.transport.requests import Request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 유튜브와 구글 스프레드시트 권한 모두 요청
SCOPES = [
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/spreadsheets"
]

def authenticate():
    creds = None
    # 새로운 권한(Spreadsheets)이 추가되었으므로 기존 토큰 무시하고 새로 발급받아야 할 수도 있지만,
    # 편의상 token_gyeongsu.pickle 이라는 별도 토큰 저장소를 씁니다.
    token_path = 'token_gyeongsu.pickle'
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
            
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                "client_secret.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)
            
    return creds

def create_blacklist_sheet(sheets_service):
    # 새로운 시트 생성
    spreadsheet = {
        'properties': {
            'title': '🚨 경수 사이버수사대 블랙리스트 🚨'
        }
    }
    spreadsheet = sheets_service.spreadsheets().create(body=spreadsheet, fields='spreadsheetId').execute()
    spreadsheet_id = spreadsheet.get('spreadsheetId')
    print(f"✅ 블랙리스트 스프레드시트 생성 완료!\n🔗 링크: https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit")
    
    # 헤더 작성
    header_values = [
        ["날짜", "악플러 아이디", "악플 내용", "원본 링크"]
    ]
    body = {
        'values': header_values
    }
    sheets_service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id, range="Sheet1!A1:D1",
        valueInputOption="RAW", body=body).execute()
        
    # 헤더 스타일링 (볼드체, 배경색 등은 생략하고 텍스트만)
    return spreadsheet_id

def log_to_sheet(sheets_service, spreadsheet_id, logs):
    if not logs:
        return
    body = {
        'values': logs
    }
    sheets_service.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id, range="Sheet1!A2:D",
        valueInputOption="RAW", body=body).execute()

def scan_comments(youtube_service, video_id):
    print(f"🔍 영상(ID: {video_id}) 댓글 수사 착수...")
    try:
        request = youtube_service.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100,
            textFormat="plainText"
        )
        response = request.execute()

        malicious_keywords = ["노잼", "별로", "쓰레기", "최악", "싫어", "지루", "구려", "악플테스트"]
        logs = []
        
        for item in response.get('items', []):
            comment = item['snippet']['topLevelComment']['snippet']
            text = comment['textDisplay']
            author = comment['authorDisplayName']
            date = comment['publishedAt']
            comment_id = item['id']
            
            # 악플 판별 로직
            is_malicious = any(kw in text for kw in malicious_keywords)
            
            if is_malicious:
                print(f"🚨 [악플 감지!] 작성자: {author}")
                link = f"https://www.youtube.com/watch?v={video_id}&lc={comment_id}"
                logs.append([date, author, text, link])
                
        return logs

    except Exception as e:
         print(f"🚨 수사 중 에러 발생: {e}")
         return []

def main():
    print("==================================================")
    print("👮‍♂️ 사이버수사대 경수 요원, 무기 점검 및 수사 개시!")
    print("==================================================")
    
    creds = authenticate()
    youtube_service = googleapiclient.discovery.build("youtube", "v3", credentials=creds)
    sheets_service = googleapiclient.discovery.build("sheets", "v4", credentials=creds)
    
    # 1. 블랙리스트 시트 생성
    spreadsheet_id = create_blacklist_sheet(sheets_service)
    
    # 2. 댓글 스캔 (타겟 영상: 4qVkucIrQdA)
    target_video_id = "4qVkucIrQdA"
    malicious_logs = scan_comments(youtube_service, target_video_id)
    
    # 임시 테스트용 악플 데이터 삽입 (채널이 클린할 경우를 대비해 시연용)
    if not malicious_logs:
        print("✅ 대표님 채널은 너무 클린합니다! (악플 0건)")
        print("💡 수사망(시트) 작동 테스트를 위해 임의의 데모 데이터를 1건 박제합니다.")
        dummy_log = [
            datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "@Hater123",
            "이 영상 완전 노잼이네 ㅡㅡ 악플테스트",
            f"https://www.youtube.com/watch?v={target_video_id}"
        ]
        malicious_logs.append(dummy_log)
    
    # 3. 구글 시트에 로깅
    log_to_sheet(sheets_service, spreadsheet_id, malicious_logs)
    print(f"\n😎 총 {len(malicious_logs)}건의 악플(또는 데모 데이터)을 블랙리스트에 박제 완료했습니다!")
    print("대표님, 시트 링크를 확인해보십시오!")

if __name__ == "__main__":
    main()
