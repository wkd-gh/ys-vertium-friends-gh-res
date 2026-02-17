from playwright.sync_api import sync_playwright
import time, os
from dotenv import load_dotenv

load_dotenv()

USER_ID = os.getenv("VERTIUM_ID")
USER_PW = os.getenv("VERTIUM_PW")

def run():
    with sync_playwright() as p:
        # 브라우저 실행 (headless=False로 설정하여 작동 과정을 눈으로 확인)
        browser = p.chromium.launch(headless=False, slow_mo=500, args=['--start-maximized'])
        # context = browser.new_context()
        context = browser.new_context(no_viewport=True)
        page = context.new_page()

        # 1. 로그인 페이지 접속
        print("1. 로그인 페이지 접속 중...")
        page.goto("https://www.ys-vertium-friends.co.kr/member/login.php")

        # 2. 아이디/비번 입력 및 로그인 클릭
        # 제공해주신 XPath를 사용하여 요소 찾기
        print("2. 로그인 정보 입력 중...")
        page.fill('//input[@placeholder="아이디"]', USER_ID)  # <-- 여기에 실제 아이디 입력
        page.fill('//input[@placeholder="비밀번호"]', USER_PW)  # <-- 여기에 실제 비밀번호 입력

        # 로그인 버튼 클릭 (type="submit" 속성과 value="로그인"을 가진 요소)
        page.click('input[type="submit"][value="로그인"]')
        
        # 로그인 완료 대기 (메인 페이지로 이동하거나 특정 요소가 로드될 때까지 대기)
        page.wait_for_load_state('networkidle')
        print("로그인 완료.")

        # 3. 예약 페이지로 이동
        target_url = "https://www.ys-vertium-friends.co.kr/live/groom.php?page_step=1&schYear=2026&schMonth=03"
        print(f"3. 예약 페이지 이동: {target_url}")
        page.goto(target_url)

        # 4. 특정 날짜/객실 클릭
        # href 속성에 해당 자바스크립트 함수가 포함된 a 태그를 찾아서 클릭
        print("4. 날짜 및 호실 선택 중 (2026-03-20, 2호실)...")
        
        # 선택자 설명: a 태그 중 href 속성에 해당 텍스트가 포함된 요소를 찾음
        room_selector = 'a[href*="select_date_room(\'2026-03-20\',\'2\',\'2호실\')"]'
        
        # 해당 요소가 화면에 보일 때까지 기다린 후 클릭
        page.wait_for_selector(room_selector)
        page.click(room_selector)

        # 5. 숙박 기간 선택 (1박)
        print("5. 숙박 기간 선택 (1박)...")
        # select 태그의 id가 bak_num이고, value가 "1"인 옵션을 선택
        page.select_option('#bak_num', '1')

        # 6. 인원 선택 (2명)
        print("6. 인원 선택 (2명)...")
        # select 태그의 id가 pep_num이고, value가 "2"인 옵션을 선택
        page.select_option('#pep_num', '2')

        # 7. 알림창(Alert) 처리 핸들러 등록
        # '다음' 버튼을 누르면 알림창이 뜨므로, 미리 이벤트를 감지하여 수락(accept)하도록 설정
        page.on("dialog", lambda dialog: dialog.accept())
        print("알림창 자동 수락 설정 완료.")

        # 8. '다음' 버튼 클릭
        print("7. '다음' 버튼 클릭 및 예약 진행...")
        # href에 check_frm1()이 포함된 a 태그 클릭
        page.click('a[href="javascript:check_frm1();"]')
        
        # 알림창 처리 후 잠시 대기 (결과 확인용)
        print("작업 완료. 10000초 후 종료합니다.")
        time.sleep(10000)

        browser.close()

if __name__ == "__main__":
    run()