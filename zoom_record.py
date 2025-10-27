import requests
import time

API_KEY = "xxxxx....."
ZOOM_MEETING_URL = "https://zoom.us/...."  # 實際 Zoom 連結

headers = {
    "Authorization": f"Token {API_KEY}",
    "Content-Type": "application/json"
}

def create_bot():
    create_bot_url = "https://us-west-2.recall.ai/api/v1/bot"
    payload = {
        "meeting_url": ZOOM_MEETING_URL,
        "recording_config": {
            "video_mixed_mp4": {},
            "audio_mixed_mp3": {}
        },
        "bot_name": "Tom"
    }
    resp = requests.post(create_bot_url, headers=headers, json=payload)
    bot_info = resp.json()
    bot_id = bot_info.get("id")
    print("Bot created and recording:", bot_id)
    return bot_id

def stop_and_leave(bot_id):
    stop_recording_url = f"https://us-west-2.recall.ai/api/v1/bot/{bot_id}/stop-recording"
    leave_url = f"https://us-west-2.recall.ai/api/v1/bot/{bot_id}/leave_call"
    requests.post(stop_recording_url, headers=headers)
    requests.post(leave_url, headers=headers)
    print(f"Bot {bot_id} recording stopped and left meeting (forced).")

def check_status(bot_id):
    get_url = f"https://us-west-2.recall.ai/api/v1/bot/{bot_id}"
    resp = requests.get(get_url, headers=headers)
    bot_info = resp.json()
    #print("DEBUG get bot info:", bot_info)
    # 用 status_changes 最後一個 code 作為現狀
    if "status_changes" in bot_info and bot_info["status_changes"]:
        return bot_info["status_changes"][-1]["code"]
    return None

# ================= 主流程 ===================
max_time = 10000            # 最長錄影時長（秒）
interval = 10            # 每幾秒檢查一次
elapsed = 0

bot_id = create_bot()

while elapsed < max_time:
    time.sleep(interval)
    elapsed += interval
    status = check_status(bot_id)
    print(f"[{elapsed}s] Bot status: {status}")

    # 若狀態不屬於"正常錄影進行中"，自動退出+重派
    # 正常錄影狀態一般為 'in_call_recording'
    if status not in ["in_call_recording", "in_call_not_recording", "joining_call", "in_waiting_room"]:
        print("Detected abnormal status, exiting and rejoining...")
        stop_and_leave(bot_id)
        bot_id = create_bot()
        elapsed = 0

# 播完最大時長或結尾安全退出
stop_and_leave(bot_id)
