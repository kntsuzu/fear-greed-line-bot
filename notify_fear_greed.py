#!/usr/bin/env python3
"""
S&P500 Fear & Greed 指数を取得し、LINEに通知するスクリプト。

環境変数:
    LINE_CHANNEL_ACCESS_TOKEN: LINE Messaging APIのチャネルアクセストークン
    LINE_USER_ID: 通知先のLINEユーザーID
"""

import json
import os
import sys
from datetime import datetime, timezone, timedelta

import requests


# ── CNN Fear & Greed Index API ──────────────────────────────────
FEAR_GREED_API_URL = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"

# ── ステータスに応じた絵文字マッピング ──────────────────────────
STATUS_EMOJI = {
    "Extreme Fear": "😱",
    "Fear": "😨",
    "Neutral": "😐",
    "Greed": "🤑",
    "Extreme Greed": "🔥",
}

# ── ステータスの日本語訳 ────────────────────────────────────────
STATUS_JP = {
    "Extreme Fear": "極度の恐怖",
    "Fear": "恐怖",
    "Neutral": "中立",
    "Greed": "強欲",
    "Extreme Greed": "極度の強欲",
}


def get_fear_greed_index() -> dict:
    """CNN Fear & Greed Indexの最新データを取得する。"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0.0.0 Safari/537.36",
    }

    resp = requests.get(FEAR_GREED_API_URL, headers=headers, timeout=30)
    resp.raise_for_status()

    data = resp.json()
    fg = data.get("fear_and_greed", {})

    score = round(fg.get("score", 0), 1)
    # APIは小文字（"fear", "extreme fear"等）を返すのでタイトルケースに正規化
    rating = fg.get("rating", "Unknown").title()
    timestamp = fg.get("timestamp", "")

    # 前日のデータも取得（あれば）
    previous_close = round(fg.get("previous_close", 0), 1)

    # 変化量
    change = round(score - previous_close, 1) if previous_close else None

    return {
        "score": score,
        "rating": rating,
        "timestamp": timestamp,
        "previous_close": previous_close,
        "change": change,
    }


def format_message(data: dict) -> str:
    """通知メッセージを整形する。"""
    score = data["score"]
    rating = data["rating"]
    change = data["change"]

    emoji = STATUS_EMOJI.get(rating, "📊")
    status_jp = STATUS_JP.get(rating, rating)

    # 日本時間で日付表示
    jst = timezone(timedelta(hours=9))
    now = datetime.now(jst)
    date_str = now.strftime("%Y/%m/%d (%a)")

    # 変化量の表示
    if change is not None and change != 0:
        change_sign = "📈 +" if change > 0 else "📉 "
        change_str = f"\n前日比: {change_sign}{change}"
    elif change == 0:
        change_str = "\n前日比: → 変化なし"
    else:
        change_str = ""

    # ゲージバーの作成 (0-100)
    gauge_len = 20
    filled = int(score / 100 * gauge_len)
    gauge = "█" * filled + "░" * (gauge_len - filled)

    msg = (
        f"━━━━━━━━━━━━━━━━━━\n"
        f"{emoji} Fear & Greed Index\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"\n"
        f"📅 {date_str}\n"
        f"\n"
        f"スコア: {score} / 100\n"
        f"ステータス: {status_jp}\n"
        f"\n"
        f"[{gauge}]\n"
        f" 恐怖 ← → 強欲{change_str}\n"
        f"\n"
        f"━━━━━━━━━━━━━━━━━━"
    )
    return msg


def send_line_message(message: str, token: str, user_id: str) -> None:
    """LINE Messaging APIでプッシュメッセージを送信する。"""
    url = "https://api.line.me/v2/bot/message/push"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }
    payload = {
        "to": user_id,
        "messages": [
            {
                "type": "text",
                "text": message,
            }
        ],
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    print("✅ LINEへの送信が完了しました。")


def main():
    dry_run = "--dry-run" in sys.argv

    # 1. Fear & Greed指数を取得
    print("📡 Fear & Greed Index を取得中...")
    try:
        data = get_fear_greed_index()
    except requests.RequestException as e:
        print(f"❌ データの取得に失敗しました: {e}")
        sys.exit(1)

    print(f"  スコア: {data['score']}  ステータス: {data['rating']}")

    # 2. メッセージを整形
    message = format_message(data)

    if dry_run:
        print("\n[dry-run モード] 以下のメッセージが送信されます:\n")
        print(message)
        return

    # 3. LINE送信
    token = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN")
    user_id = os.environ.get("LINE_USER_ID")

    if not token or not user_id:
        print("❌ 環境変数が設定されていません。")
        print("   LINE_CHANNEL_ACCESS_TOKEN と LINE_USER_ID を設定してください。")
        sys.exit(1)

    try:
        send_line_message(message, token, user_id)
    except requests.RequestException as e:
        print(f"❌ LINEへの送信に失敗しました: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
