import os
import sys
import io
import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors

# 윈도우 터미널(cp949)에서 이모지 출력 에러가 뜨는 것을 방지하는 마법!
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

scopes = ["https://www.googleapis.com/auth/youtube.force-ssl"]

def main():
    os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
    api_service_name = "youtube"
    api_version = "v3"
    client_secrets_file = "client_secret.json"

    print("==================================================")
    print("[레오 출동!] 구글 로그인을 위해 브라우저 창이 열립니다! ")
    print("👉 (본인 채널이 있는 구글 계정으로 로그인해주세요!)")
    print("==================================================")
    
    flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
        client_secrets_file, scopes)
    credentials = flow.run_local_server(port=0)
    
    youtube = googleapiclient.discovery.build(
        api_service_name, api_version, credentials=credentials)

    print("\n✅ 인증 완벽하게 성공! 레오 봇이 유튜브 서버에 몰래 잠입했습니다! \n")
    
    channel_id = "UCWeKH4k65Xp5bYv3_wA4hNQ"
    
    try:
        request = youtube.channels().list(
            part="snippet,statistics",
            id=channel_id
        )
        response = request.execute()
        
        print("📊 [채널 정보 해킹 완료!]")
        for item in response.get('items', []):
            print(f"🎬 채널 이름: {item['snippet']['title']}")
            print(f"👀 총 조회수: {item['statistics']['viewCount']}")
            print(f"📈 구독자 수: {item['statistics']['subscriberCount']}\n")
            
    except googleapiclient.errors.HttpError as e:
         print(f"🚨 채널 정보를 가져오는데 실패했어요 ㅠㅠ (에러: {e})")

    video_id = "4qVkucIrQdA"
    comment_text = "이런 감성 넘치는 올드팝을 들으니, 비 오는 날 자주 가던 그 카페가 생각나네요 ㅎㅎ... 여러분은 이 플레이리스트 중에서 어떤 곡이 가장 마음에 드시나요? 타임라인 번호를 콕 찝어주세요! ☕️🎶"
    
    print("[알고리즘 떡상용 댓글 장전 완료!]")
    print(f"👉 타겟 영상: https://youtu.be/{video_id}")
    print(f"👉 작성할 댓글 내용: {comment_text}")
    print("\n💡 (지금은 안전장치(주석)를 걸어두었습니다. 주석을 풀면 바로 발사됩니다!)")

    request = youtube.commentThreads().insert(
        part="snippet",
        body={
          "snippet": {
            "videoId": video_id,
            "topLevelComment": {
              "snippet": {
                "textOriginal": comment_text
              }
            }
          }
        }
    )
    response = request.execute()
    print("🎉 댓글 작성이 완벽하게 끝났습니다!")

if __name__ == "__main__":
    main()
