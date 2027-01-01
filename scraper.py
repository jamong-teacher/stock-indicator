import json
import os
import re
import time
import requests
from bs4 import BeautifulSoup

GALLERY_ID = "stockus"
URL = f"https://m.dcinside.com/board/{GALLERY_ID}"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-S908N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://m.dcinside.com/"
}
DATA_FILE = "data.json"
WINDOW_SECONDS = 3600  # 최근 1시간 유지

TIER_KEYWORDS = {
    2.0: [
        "한강", "마포대교", "마포", "한강수온", "수온체크", "다이빙", "입수", "옥상", "뛰어내", "번개탄",
        "파산", "파산신청", "개인회생", "청산", "강제청산", "반대매매", "마진콜", "상폐", "상장폐지", "거래정지",
        "휴지조각", "깡통", "전멸", "나락", "나락행", "지옥", "지옥행", "저승", "멸망", "멸망전",
        "끝났", "끝났다", "망했", "망했다", "망함", "망한", "망해", "인생망", "인생종료", "인생하직",
        "인생리셋", "이번생은", "다음생", "환생", "재기불능", "회생불가", "계좌녹", "계좌삭제", "계삭", "앱삭제",
        "어플삭제", "주식삭제", "삭제엔딩", "갤탈", "폭락", "대폭락", "떡락", "서킷", "사이드카", "대공황",
        "리만", "IMF", "곡소리", "줄초상", "피바다", "블랙먼데이", "대참사", "재앙", "투매", "패닉셀",
        "항복", "죽고싶", "죽겠", "뒤지겠", "뒈졌", "뒤졌다", "자살", "투신", "운지", "재기",
        "살자", "다죽자", "같이죽자", "살려줘", "살려주세요", "제발살려", "전원사망", "번지대", "삭제", "주석",
        "마오"
    ],
    1.5: [
        "물렸", "물린", "물림", "처물렸", "물렸다", "털렸", "상투", "고점매수", "박살", "개박살",
        "폭망", "개망", "쓰레기", "잡주", "개잡주", "설거지", "물량받이", "패닉", "공포", "하한가",
        "음봉", "침체", "급락", "추락", "수직낙하", "곤두박질", "쳐박", "꼬라박", "폭포수", "줄줄새",
        "흘러내", "처참", "눈물", "오열", "멘붕", "손절", "포기", "지하실", "시체", "무덤",
        "도망", "손실", "원금손실", "마이너스", "파란불", "파란나라", "퍼렇", "시퍼렇", "파랗", "녹았",
        "녹는", "증발", "반토막", "토막", "빚투", "영끌", "거지", "노숙", "서울역", "폐지",
        "박스줍", "일용직", "노가다", "쿠팡", "상하차", "딸배", "배달", "라멘", "삼각김밥", "강제다이어트",
        "본업", "폐기", "신저가", "물량떠넘기기", "개미털기", "어닝쇼크", "쇼크", "폭탄", "작살", "거덜",
        "쪽박", "ㅈ댐", "클났다", "ㅈㅈ", "퇴학", "병신새끼", "개병신", "앰창", "애미", "느금",
        "뒤진", "창녀", "창놈", "개돼지", "능지", "지능수준", "흑우새끼", "호구새끼", "물린병신", "주린이새끼",
        "주포새끼", "세력새끼", "작전질", "16층", "90층"
    ],
    1.0: [
        "사기", "조작", "작전", "유증", "유상증자", "전환사채", "물적분할", "배당컷", "적자", "악재",
        "전쟁", "금리인상", "인플레", "스태그", "리세션", "버블", "거품", "고평가", "고점", "떨어",
        "빠지", "밀리", "답없", "노답", "개노답", "암울", "최악", "후회", "접는다", "떠난다",
        "짜증", "화나", "빡침", "열받", "어질어질", "현타", "토나오", "역겹", "할말하않", "혼돈",
        "어떡", "어쩌냐", "실화냐", "실화임", "이거맞냐", "제정신이냐", "불안", "우려", "위기", "경고",
        "하락장", "약세장", "지옥장", "가두리", "횡보지옥", "데드캣", "죽은고양이", "개미지옥", "패대기", "빙하기",
        "존버", "강제장투", "호구", "흑우", "관망단", "다큰낙타", "황말운", "설마", "살려", "제발",
        "지친다", "지겹", "욕나", "씨발", "시발", "ㅅㅂ", "ㅆㅂ", "씹", "좆", "ㅈ됐",
        "좆됐", "ㅈ같", "좆같", "ㅈ망", "개같", "개씨발", "개좆", "병신", "ㅂㅅ", "븅신",
        "등신", "씹새", "새끼", "미친새끼", "개새끼", "애미뒤진", "지랄", "개지랄", "염병", "옘병",
        "창렬", "망할", "조졌", "조짐", "조졌다", "코리안디스카운트", "디스카운트", "개국장", "씹국장", "헬조선",
        "지능순", "국장탈출", "국장망", "씹미장", "개미장", "주갤망", "미주갤망", "갤망", "외인매도", "기관매도",
        "외인탈출", "공매도", "비명", "통곡", "주린이", "롱숭이", "아가리", "애개리", "아가"
    ]
}

def score_title(title: str):
    normalized = re.sub(r"\s+", "", title).upper()
    for weight in (2.0, 1.5, 1.0):
        for kw in TIER_KEYWORDS[weight]:
            if kw in normalized:
                return weight, kw
    return 0.0, ""

def fetch_posts():
    resp = requests.get(URL, headers=HEADERS, timeout=15)
    print(f"응답 코드: {resp.status_code}")
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    items = soup.select("ul.gall-detail-lst li")
    now = time.time()
    posts = []

    for item in items:
        link = item.select_one("a.lt")
        title_tag = item.select_one("span.subjectin")
        if not link or not title_tag:
            continue
        href = link.get("href", "")
        match = re.search(r"/board/stockus/(\d+)", href)
        if not match:
            continue
        post_id = match.group(1)
        title = title_tag.get_text(strip=True)
        weight, kw = score_title(title)
        posts.append({
            "id": post_id,
            "title": title,
            "weight": weight,
            "keyword": kw,
            "ts": now
        })
    print(f"수집된 게시글 수: {len(posts)}개")
    return posts

def main():
    now = time.time()
    existing_posts = []
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                existing_posts = json.load(f).get("posts", [])
        except Exception:
            existing_posts = []

    # 기존 글 중 1시간 이내 데이터만 유지
    cutoff = now - WINDOW_SECONDS
    post_map = {p["id"]: p for p in existing_posts if p.get("ts", 0) >= cutoff}

    # 새 글 수집 및 병합
    new_posts = fetch_posts()
    for p in new_posts:
        if p["id"] not in post_map:
            post_map[p["id"]] = p

    all_posts = sorted(post_map.values(), key=lambda x: int(x["id"]), reverse=True)
    total = len(all_posts)
    tier2 = sum(1 for p in all_posts if p["weight"] == 2.0)
    tier15 = sum(1 for p in all_posts if p["weight"] == 1.5)
    tier1 = sum(1 for p in all_posts if p["weight"] == 1.0)
    fear_total = tier2 + tier15 + tier1
    total_weight = sum(p["weight"] for p in all_posts)

    result = {
        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S (UTC)", time.gmtime(now)),
        "total_posts": total,
        "fear_posts": fear_total,
        "fear_ratio": round((fear_total / total * 100), 1) if total > 0 else 0.0,
        "avg_intensity": round((total_weight / total), 2) if total > 0 else 0.0,
        "tiers": {"tier2": tier2, "tier15": tier15, "tier1": tier1},
        "posts": all_posts[:100]  # 최근 100개만 저장
    }

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
