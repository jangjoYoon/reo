import os
import sys
import io
import pickle
import google_auth_oauthlib.flow
import googleapiclient.discovery
from google.auth.transport.requests import Request

# 터미널 한글/이모지 깨짐 방지용
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

scopes = ["https://www.googleapis.com/auth/youtube.force-ssl"]

def main():
    os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
    
    creds = None
    # 이번에는 token.pickle 파일에 인증 정보를 저장해서 다음부턴 브라우저 안열리게 진화시켰습니다!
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
        # 훔쳐온(?) 로그인 토큰을 파일로 저장해둡니다.
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    youtube = googleapiclient.discovery.build("youtube", "v3", credentials=creds)

    # 타겟 영상: 7080 감성 드라이브 플레이리스트
    video_id = "4qVkucIrQdA"
    
    try:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=30, # 최신 댓글 30개를 긁어옵니다
            textFormat="plainText",
            order="time" # 최신순
        )
        response = request.execute()

        print("=== 📊 레오의 유튜브 댓글 데이터 마이닝 완료 ===")
        for item in response.get('items', []):
            comment = item['snippet']['topLevelComment']['snippet']
            # 작성자와 텍스트 출력
            print(f"- [{comment['authorDisplayName']}]: {comment['textDisplay']}")
            
    except Exception as e:
         print(f"🚨 에러 발생: {e}")

if __name__ == "__main__":
    main()
